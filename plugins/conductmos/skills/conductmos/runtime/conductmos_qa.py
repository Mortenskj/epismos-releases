"""conductMOS rendered check: open a built presentation in a browser that is already on this computer and measure it.

Python 3.10+ standard library only. Nothing is installed or downloaded, and no model is called. The browser is a
Chrome, Edge or Chromium found on the computer; it runs without a window, with an empty temporary profile, and is
closed again. While it runs it listens for this script on a port that only this computer can reach.
If no such browser is found, or it stops answering, the check is NOT_RUN. NOT_RUN is never a PASS.
"""
from __future__ import annotations

import base64
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

FRAME_WAIT = 4    # seconds a graphic gets to answer before it is taken to hang
SLOW_WAIT = 20    # seconds a graphic gets to appear at all, on a busy computer, before the check says it could not look


class NoBrowser(Exception):
    """No usable browser, or it would not start or show the presentation. The check could not run."""


class Unresponsive(RuntimeError):
    """The browser, a page or a graphic did not answer in time."""


def find_browser(explicit: str | None = None) -> str | None:
    if explicit:
        return explicit if os.path.isfile(explicit) else None
    names = [os.environ.get("CONDUCTMOS_BROWSER")]
    if sys.platform == "win32":
        for root in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"), os.environ.get("LOCALAPPDATA")):
            if root:
                names += [root + r"\Google\Chrome\Application\chrome.exe", root + r"\Microsoft\Edge\Application\msedge.exe"]
    elif sys.platform == "darwin":
        names += [f"/Applications/{n}.app/Contents/MacOS/{n}" for n in ("Google Chrome", "Microsoft Edge", "Chromium")]
    else:
        names += [shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge")]
    return next((n for n in names if n and os.path.isfile(n)), None)


class _Socket:
    """The few lines of WebSocket a local browser needs: text frames out (masked), frames in."""

    def __init__(self, url: str):
        hostport, path = url[len("ws://"):].split("/", 1)
        host, port = hostport.split(":")
        self.s = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.s.recv(4096)
            if not chunk:
                raise NoBrowser("the browser closed the connection")
            buf += chunk
        if b" 101 " not in buf.split(b"\r\n", 1)[0]:
            raise NoBrowser("the browser refused the connection")
        self.buf, self.partial = buf.split(b"\r\n\r\n", 1)[1], b""

    def _frame(self, opcode: int, data: bytes) -> None:
        n, mask = len(data), os.urandom(4)
        head = bytes([0x80 | opcode]) + (bytes([0x80 | n]) if n < 126 else bytes([0x80 | 126]) + struct.pack(">H", n)
                                         if n < 65536 else bytes([0x80 | 127]) + struct.pack(">Q", n))
        self.s.sendall(head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def send(self, text: str) -> None:
        self._frame(1, text.encode())

    def _take(self) -> tuple[int, bytes]:
        """One whole frame. Nothing leaves the buffer before the frame is all there, so a timeout in the middle of
        a long message loses nothing and the next read carries on where this one stopped."""
        while True:
            b = self.buf
            if len(b) >= 2:
                n, at = b[1] & 127, 2
                if n == 126:
                    n, at = (struct.unpack(">H", b[2:4])[0], 4) if len(b) >= 4 else (None, 4)
                elif n == 127:
                    n, at = (struct.unpack(">Q", b[2:10])[0], 10) if len(b) >= 10 else (None, 10)
                if n is not None and len(b) >= at + n:
                    self.buf = b[at + n:]
                    return b[0], b[at:at + n]
            chunk = self.s.recv(65536)
            if not chunk:
                raise EOFError("the browser closed the connection")
            self.buf += chunk

    def recv(self) -> str:
        while True:
            b0, payload = self._take()
            opcode = b0 & 15
            if opcode == 9:
                self._frame(10, payload)
            elif opcode == 8:
                raise EOFError("the browser closed the connection")
            elif opcode in (0, 1, 2):
                self.partial += payload
                if b0 & 0x80:
                    message, self.partial = self.partial, b""
                    return message.decode("utf-8", "replace")


def _port(port_file: Path) -> str | None:
    """The port the browser wrote down, or None while the file is missing, empty or still being written.
    On Windows the file can be locked for a moment while the browser writes it; that is "not yet", not a failure."""
    try:
        return port_file.read_text().split()[0]
    except (OSError, IndexError):
        return None


class Browser:
    """One browser without a window. Use as: with Browser(path) as b: ..."""

    def __init__(self, exe: str, size: tuple[int, int] = (1632, 1060)):
        self.profile = tempfile.mkdtemp(prefix="conductmos-qa-")
        self.frames: dict[str, dict] = {}        # session of a graphic frame -> {"frame": its id, "parent": the page's session}
        self.stuck: set[str] = set()             # sessions of graphic frames that did not answer
        self.graphic_sessions: set[str] = set()  # every graphic frame's session there has been, also those that are gone
        self.thrown: list[tuple[str, str]] = []  # (session, message) for every script error, in pages and graphic frames
        self._id = 0
        try:
            self.proc = subprocess.Popen(
                [exe, "--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + self.profile, "--no-first-run",
                 "--no-default-browser-check", "--disable-extensions", "--window-size=%d,%d" % size, "about:blank"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as exc:
            shutil.rmtree(self.profile, ignore_errors=True)
            raise NoBrowser(f"the browser could not be started: {exc}") from exc
        try:
            end = time.time() + 20
            while (port := _port(Path(self.profile, "DevToolsActivePort"))) is None:
                if time.time() > end or self.proc.poll() is not None:
                    raise NoBrowser("the browser did not start")
                time.sleep(.05)
            direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))   # this computer only: never through a proxy
            version = json.load(direct.open(f"http://127.0.0.1:{port}/json/version", timeout=10))
            self.name = version.get("Browser", "unknown browser")
            self.ws = _Socket(version["webSocketDebuggerUrl"])
            target = [t for t in self.call("Target.getTargets")["targetInfos"] if t["type"] == "page"][0]["targetId"]
            self.page = self.attach(target)
        except NoBrowser:
            self.close()
            raise
        except (OSError, EOFError, KeyError, IndexError, ValueError, RuntimeError) as exc:
            self.close()
            raise NoBrowser(f"the browser could not be reached: {exc}") from exc
        except BaseException:   # also when the user stops the run: leave no browser and no folder behind
            self.close()
            raise

    def __enter__(self) -> "Browser":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def close(self) -> None:
        proc = getattr(self, "proc", None)
        if proc is not None:
            try:
                self._send("Browser.close")
            except Exception:
                pass
            try:
                proc.wait(5)
            except Exception:
                proc.terminate()
                try:
                    proc.wait(5)
                except Exception:
                    proc.kill()
        for _ in range(20):
            shutil.rmtree(self.profile, ignore_errors=True)
            if not os.path.exists(self.profile):
                break
            time.sleep(.1)

    # --- the protocol -------------------------------------------------------------------------------------------
    def _send(self, method: str, params: dict | None = None, session: str | None = None) -> int:
        self._id += 1
        message = {"id": self._id, "method": method, "params": params or {}}
        if session:
            message["sessionId"] = session
        self.ws.send(json.dumps(message))
        return self._id

    def _seen(self, e: dict) -> None:
        method, p = e.get("method"), e.get("params", {})
        if method == "Target.attachedToTarget":
            # a graphic frame starts paused: switch its error reporting on, then let it run
            session = p["sessionId"]
            if p["targetInfo"]["type"] == "iframe":
                self.frames[session] = {"frame": p["targetInfo"]["targetId"], "parent": e.get("sessionId")}
                self.graphic_sessions.add(session)
            self._send("Runtime.enable", session=session)
            self._send("Runtime.runIfWaitingForDebugger", session=session)
        elif method == "Target.detachedFromTarget":
            self.frames.pop(p.get("sessionId"), None)
            self.stuck.discard(p.get("sessionId"))
        elif method == "Runtime.exceptionThrown":
            d = p["exceptionDetails"]
            self.thrown.append((e.get("sessionId", ""), (d.get("exception", {}).get("description") or d.get("text") or "").split("\n")[0][:200]))

    def call(self, method: str, params: dict | None = None, session: str | None = None, timeout: float = 30) -> dict:
        want, end = self._send(method, params, session), time.time() + timeout
        try:
            while True:
                left = end - time.time()
                if left <= 0:
                    raise Unresponsive(f"no answer to {method} within {timeout:g} seconds")
                self.ws.s.settimeout(left)
                try:
                    r = json.loads(self.ws.recv())
                except (socket.timeout, TimeoutError):
                    raise Unresponsive(f"no answer to {method} within {timeout:g} seconds") from None
                if r.get("id") == want:
                    if "error" in r:
                        raise RuntimeError(f"{method}: {r['error'].get('message')}")
                    return r["result"]
                self._seen(r)
        finally:
            self.ws.s.settimeout(30)

    def pump(self, seconds: float) -> None:
        end = time.time() + seconds
        try:
            while True:
                left = end - time.time()
                if left <= 0:
                    break
                self.ws.s.settimeout(max(.01, left))
                try:
                    self._seen(json.loads(self.ws.recv()))
                except (socket.timeout, TimeoutError):
                    break
        finally:
            self.ws.s.settimeout(30)

    def attach(self, target: str) -> str:
        session = self.call("Target.attachToTarget", {"targetId": target, "flatten": True})["sessionId"]
        self.call("Target.setAutoAttach", {"autoAttach": True, "waitForDebuggerOnStart": True, "flatten": True}, session)
        for domain in ("Page.enable", "Runtime.enable", "DOM.enable"):
            self.call(domain, session=session)
        return session

    # --- what a check needs --------------------------------------------------------------------------------------
    def ev(self, expression: str, session: str | None = None, timeout: float = 30):
        r = self.call("Runtime.evaluate", {"expression": expression, "returnByValue": True, "awaitPromise": True}, session or self.page, timeout)
        if "exceptionDetails" in r:
            raise RuntimeError("the page could not answer: " + (r["exceptionDetails"].get("exception", {}).get("description") or r["exceptionDetails"].get("text", "")).split("\n")[0])
        return r["result"].get("value")

    def wait(self, expression: str, seconds: float = 5, session: str | None = None) -> bool:
        end = time.time() + seconds
        while time.time() < end:
            try:
                if self.ev(expression, session, timeout=max(.2, end - time.time())):
                    return True
            except RuntimeError:
                pass
            self.pump(.05)
        return False

    def mine(self) -> tuple[list[str], bool]:
        """The sessions of the graphic frames that are on the page now, and whether every frame on the page has one.
        Counting is not enough: when a slide is drawn again, the frame from before can still be on its way out
        while the new one is not yet here."""
        # measured 2026-11-13: a graphic's frame is not in the page's frame tree; its id is on the page's own iframe element
        root = self.call("DOM.getDocument", {"depth": 0}, self.page)["root"]["nodeId"]
        nodes = self.call("DOM.querySelectorAll", {"nodeId": root, "selector": "iframe"}, self.page)["nodeIds"]
        now = [self.call("DOM.describeNode", {"nodeId": n}, self.page)["node"].get("frameId") for n in nodes]
        by_frame = {f["frame"]: s for s, f in self.frames.items() if f["parent"] == self.page}
        return [by_frame[i] for i in now if i in by_frame], all(i in by_frame for i in now)

    def settle(self, seconds: float = 4) -> None:
        """Wait until every graphic frame on the page can be reached, and each has finished loading or is known to hang."""
        self.pump(.1)
        end = time.time() + seconds
        while True:
            try:
                sessions, ready = self.mine()
            except Unresponsive:
                raise
            except RuntimeError:
                sessions, ready = [], False   # the page is between two documents
            for session in sessions if ready else []:
                if session in self.stuck:
                    continue
                try:
                    ready = ready and self.ev("document.readyState==='complete'", session, timeout=FRAME_WAIT)
                except Unresponsive:
                    self.stuck.add(session)
                except RuntimeError:
                    ready = False   # a frame that is on its way out or in
            if ready or time.time() > end:
                break
            self.pump(.05)
        self.pump(.05)

    def open(self, url: str) -> None:
        error = self.call("Page.navigate", {"url": url}, self.page).get("errorText")
        if error:
            raise NoBrowser(f"the browser could not open the presentation: {error}")
        self.wait("document.readyState==='complete'")
        self.settle()

    def resize(self, width: int, height: int) -> None:
        self.call("Emulation.setDeviceMetricsOverride", {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False}, self.page)
        self.settle()

    def key(self, key: str, session: str | None = None) -> None:
        named = {"ArrowRight": ("ArrowRight", 39), "ArrowLeft": ("ArrowLeft", 37), "Escape": ("Escape", 27), " ": ("Space", 32)}
        code, vk = named[key] if key in named else ("Key" + key.upper(), ord(key.upper()))
        for kind in ("keyDown", "keyUp"):
            self.call("Input.dispatchKeyEvent", {"type": kind, "key": key, "code": code, "windowsVirtualKeyCode": vk}, session or self.page)
        self.settle()

    def click(self, selector: str, session: str | None = None) -> None:
        """A real click (the browser counts it as the user's own), in the middle of the element."""
        x, y = self.ev(f"(()=>{{const e=document.querySelector({json.dumps(selector)});e.scrollIntoView({{block:'center'}});"
                       "const r=e.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2];})()", session)
        for kind in ("mousePressed", "mouseReleased"):
            self.call("Input.dispatchMouseEvent", {"type": kind, "x": x, "y": y, "button": "left", "clickCount": 1}, session or self.page)
        self.settle()

    def shot(self, path: Path, clip: dict | None = None) -> None:
        params = {"format": "png"}
        if clip:
            params["clip"] = dict(clip, scale=1)
        Path(path).write_bytes(base64.b64decode(self.call("Page.captureScreenshot", params, self.page)["data"]))

    def graphics(self) -> list[dict]:
        """Every graphic frame on the page now: which block it sits in (counted among the stage's blocks), its
        session, whether it draws anything, and whether it hangs."""
        out = []
        for session in self.mine()[0]:
            try:
                owner = self.call("DOM.getFrameOwner", {"frameId": self.frames[session]["frame"]}, self.page)
                obj = self.call("DOM.resolveNode", {"backendNodeId": owner["backendNodeId"]}, self.page)["object"]["objectId"]
                where = self.call("Runtime.callFunctionOn", {"objectId": obj, "returnByValue": True, "functionDeclaration":
                                  "function(){const b=this.closest('.block'),s=this.closest('.stage');return {index:b&&s?[...s.querySelectorAll(':scope > .block[data-el-id]')].indexOf(b):-1,title:this.title,sandbox:this.getAttribute('sandbox')};}"},
                                  self.page)["result"]["value"]
            except (RuntimeError, KeyError):
                continue    # the frame went away while we asked
            inside = {"drawn": False, "reachesParent": False, "stuck": session in self.stuck}
            if not inside["stuck"]:
                try:
                    # drawn: some words, or an element that takes up room. A script, a style sheet or an empty box takes up none.
                    inside.update(self.ev("(()=>{const b=document.body;"
                                          "const box=b?[...b.querySelectorAll('*')].some(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0;}):false;"
                                          "return {drawn:box||!!(b&&b.innerText.trim()),reachesParent:(()=>{try{return !!parent.document}catch(e){return false}})()};})()", session, timeout=FRAME_WAIT))
                except Unresponsive:
                    self.stuck.add(session)
                    inside["stuck"] = True
                except RuntimeError:
                    continue
            out.append(dict(where, session=session, **inside))
        return sorted(out, key=lambda g: g["index"])


# ================================================================================================================
# The check itself
# ================================================================================================================
SIZES = (("full", 1632, 1060), ("small", 816, 603))   # full: the slide is drawn at its own size; small: about half
SCOPE = "Every slide and step at settled layout in {browser} at {sizes}; not a human review, not other browsers, not a projector or a rehearsal"
NOT_PLANTED = ["link-wrong", "walk-broken", "graphic-unchecked"]   # kinds the self-test does not plant; the tests cover them
# faults in the presentation's own machinery, or places the check could not look: these can never be excused with --allow
NEVER_ALLOW = ("page-error", "walk-broken", "link-wrong", "overview-broken", "graphic-unchecked")
STILL = re.compile(r"slide-\d+-step-\d+\.png")
STAGE_SETTLED = """(()=>{const stage=document.querySelector('.stage');if(!stage)return false;
return !stage.querySelector('.motion-performing,.motion-exit,.motion-packet')&&
!stage.getAnimations({subtree:true}).some(a=>a.playState==='running'||a.pending);})()"""
MEASURE = """(()=>{const stage=document.querySelector('.stage');if(!stage)return null;const s=stage.getBoundingClientRect();
return {stage:{x:s.left,y:s.top,width:s.width,height:s.height},blocks:[...stage.querySelectorAll(':scope > .block[data-el-id]')].map(b=>{const r=b.getBoundingClientRect(),i=b.querySelector('img');
return {id:b.dataset.elId,cut:b.scrollHeight>b.clientHeight+1||b.scrollWidth>b.clientWidth+1,outside:r.left<s.left-1||r.top<s.top-1||r.right>s.right+1||r.bottom>s.bottom+1,broken:!!i&&i.complete&&i.naturalWidth===0};})};})()"""


def levels(slide: dict) -> list[int]:
    return [0] + sorted({e["reveal"] for e in slide["elements"] if e["reveal"] > 0})


def _short(words: str, n: int = 40) -> str:
    words = " ".join(words.split())
    return words if len(words) <= n else words[:n - 3] + "..."


class _Findings:
    """Each fault once, however many times it was seen (a graphic is drawn again at every step and size)."""

    def __init__(self, project: dict):
        self.project, self.by_key = project, {}

    def add(self, kind: str, slide: int | None, element: str | None, what: str, size: str | None = None) -> None:
        s = self.project["slides"][slide] if slide is not None else None
        key = f"{kind}:{s['id'] if s else '-'}/{element or '-'}"
        f = self.by_key.setdefault(key, {"key": key, "kind": kind, "slide": slide + 1 if s else 0, "slideId": s["id"] if s else None,
                                         "title": s["title"] if s else "", "element": element, "what": what, "sizes": []})
        if size and size not in f["sizes"]:
            f["sizes"].append(size)

    def list(self) -> list[dict]:
        return sorted(self.by_key.values(), key=lambda f: (f["slide"] or 10 ** 6, f["element"] or "", f["kind"]))


def data_findings(project: dict, found: _Findings) -> None:
    """What can be seen in the project itself, without a browser."""
    for i, s in enumerate(project["slides"]):
        if not s["title"].strip():
            found.add("no-title", i, None, "the slide has no title")
        lv = levels(s)
        for key in s.get("stepNotes", {}):
            if int(key) not in lv:
                found.add("step-note-orphan", i, f"step-{key}", f"the words for step {key} are never shown: nothing appears at that step")
        for level in lv[1:]:
            new = [e for e in s["elements"] if e["reveal"] == level]
            if all(e["opacity"] == 0 or (e["type"] == "text" and not e["text"].strip()) or (e["type"] == "html" and not e["code"].strip()) for e in new):
                found.add("empty-step", i, new[0]["id"], f"step {lv.index(level) + 1} shows nothing new")
        for e in s["elements"]:
            if e["type"] == "image" and not e["alt"].strip():
                found.add("image-no-description", i, e["id"], "the picture has no description (alt text)")
            if e["type"] == "html" and not e["title"].strip():
                found.add("graphic-no-title", i, e["id"], "the graphic has no title for screen readers")


def rendered_findings(project: dict, page: Path, exe: str, found: _Findings, shots: Path | None = None, tamper: dict | None = None) -> tuple[str, int]:
    """Walk every slide and step with the presentation's own Next button and measure what is drawn.
    Each size gets a browser of its own: measured 2026-11-13, a graphic that hangs can keep the same browser from
    starting any graphic frame after the page is loaded again."""
    slides = project["slides"]
    expected = [(i, k) for i, s in enumerate(slides) for k in range(len(levels(s)))]
    name = ""
    for size, width, height in SIZES:
        with Browser(exe) as b:
            name, owner = b.name, {}

            def look(i: int, k: int, measure: bool) -> dict | None:
                s = slides[i]
                visible = [e for e in s["elements"] if e["reveal"] <= levels(s)[k]]
                # Native entrances can create masked text, displaced glyphs, matched overlays and outgoing
                # clones. Wait for finite stage effects; the canvas backdrop and sandbox graphics stay live.
                # Never turn off motion globally: normal-motion graphic code still needs error reporting.
                settings = {**project.get("motion", {}), **s.get("motion", {})}
                gap = settings.get("wordGapMs", 0) if settings.get("text") != "still" else 0
                words = max((len(e["text"].split()) for e in visible if e["type"] == "text"), default=0)
                # A deliberately long phrase may take longer than the usual five-second grace period.
                wait_seconds = 5 + max(0, words - 1) * gap / 1000
                if not b.wait(STAGE_SETTLED, seconds=wait_seconds):
                    found.add("walk-broken", i, None, "the stage entrance did not settle before layout measurement")
                    return None
                drawn = b.ev(MEASURE)
                if not drawn or len(drawn["blocks"]) != len(visible):
                    found.add("walk-broken", i, None, f"step {k + 1} draws {len(drawn['blocks']) if drawn else 0} elements, the project has {len(visible)}")
                    return drawn
                if [d["id"] for d in drawn["blocks"]] != [e["id"] for e in visible]:
                    found.add("walk-broken", i, None, "the drawn elements differ from the project's order or IDs")
                    return drawn
                def placed() -> list[dict]:
                    return [g for g in b.graphics() if 0 <= g["index"] < len(visible) and visible[g["index"]]["type"] == "html"]
                graphics = placed()
                if measure and len(graphics) < sum(e["type"] == "html" for e in visible):
                    b.settle(SLOW_WAIT)   # a busy computer can be slow to start a graphic: wait properly before saying it could not be seen
                    graphics = placed()
                for n, e in enumerate(visible):
                    if measure and e["type"] == "html" and n not in {g["index"] for g in graphics}:   # never pass over what was not seen
                        found.add("graphic-unchecked", i, e["id"], "the check could not look into this graphic (a graphic that hangs earlier in the presentation can cause this)")
                for g in graphics:
                    e = visible[g["index"]]
                    owner[g["session"]] = (i, e["id"])
                    if g["stuck"]:
                        found.add("graphic-hangs", i, e["id"], "the graphic does not answer: its script may never stop")
                    elif measure and not g["drawn"]:
                        found.add("graphic-empty", i, e["id"], "the graphic draws nothing", size)
                if measure:
                    for e, d in zip(visible, drawn["blocks"]):
                        if e["type"] == "text" and d["cut"]:
                            found.add("text-cut", i, e["id"], f'the text does not fit its box and is cut off: "{_short(e["text"])}"', size)
                        if d["outside"]:
                            found.add("outside-canvas", i, e["id"], "is drawn outside the slide", size)
                        if e["type"] == "image" and d["broken"]:
                            found.add("image-broken", i, e["id"], "the picture does not load", size)
                return drawn

            b.resize(width, height)
            b.open(page.as_uri())
            if not b.ev("typeof window.conductMOSStatus==='function'"):
                raise NoBrowser("the presentation did not start in the browser")
            if tamper:
                b.ev(tamper["load"])
                b.settle()
            for at, (i, k) in enumerate(expected):
                st = b.ev("window.conductMOSStatus()")
                if (st["slide"], st["step"]) != (i, k):
                    found.add("walk-broken", i, None, f"Next led to slide {st['slide'] + 1} step {st['step'] + 1}, not to slide {i + 1} step {k + 1}")
                    break
                drawn = look(i, k, True)
                if shots and size == "full" and drawn:
                    b.shot(shots / f"slide-{i + 1:02}-step-{k + 1}.png", drawn["stage"])
                if at < len(expected) - 1:
                    b.ev("document.querySelector('[data-action=next]').click()")
                    b.settle()
            if size == "full":   # the overview and the slide links, once
                b.key("m")
                if tamper:
                    b.ev(tamper["overview"])
                if b.ev("[...document.querySelectorAll('#overview-list .overview-card')].map(c=>c.getAttribute('href'))") != [f"#s{n + 1}" for n in range(len(slides))]:
                    found.add("overview-broken", None, None, "the overview does not list every slide")
                b.ev("document.getElementById('slide-overview').close()")
                for i in range(len(slides)):
                    b.ev(f"location.hash='#s{i + 1}'")
                    b.settle()
                    st = b.ev("window.conductMOSStatus()")
                    if st["slide"] != i:
                        found.add("link-wrong", i, None, f"the link #s{i + 1} opens slide {st['slide'] + 1}")
                    else:
                        look(i, 0, False)   # only to know which graphic an error belongs to; every graphic was measured in the walk
            b.pump(.2)
            for session, message in b.thrown:
                if session in owner:
                    found.add("graphic-error", owner[session][0], owner[session][1], "the graphic's script fails: " + message)
                elif session not in b.graphic_sessions:   # a graphic the walk could not place is already named as unchecked
                    found.add("page-error", None, None, "a script on the page fails: " + message)
    return name, len(expected)


def selftest_project() -> tuple[dict, dict, set]:
    """A presentation with one of each fault the check can plant, and one sound slide that must stay clean."""
    png = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

    def t(id, y, words, reveal=0):
        return {"id": id, "type": "text", "x": 100, "y": y, "w": 700, "h": 80, "opacity": 100, "reveal": reveal, "text": words, "size": 40,
                "color": "#263236", "font": "system", "bold": False, "align": "left"}

    def g(id, x, title, code):
        return {"id": id, "type": "html", "x": x, "y": 300, "w": 300, "h": 200, "opacity": 100, "reveal": 0, "title": title, "code": code}

    def pic(id, x, asset, alt):
        return {"id": id, "type": "image", "x": x, "y": 300, "w": 200, "h": 200, "opacity": 100, "reveal": 0, "asset": asset, "alt": alt, "fit": "contain"}

    def slide(id, title, elements, **more):
        return dict({"id": id, "title": title, "duration": 10, "notes": "", "cue": "", "elements": elements}, **more)

    project = {"format": "conductMOS", "version": 1, "id": "qa-selftest", "title": "qa self-test", "width": 1600, "height": 900,
               "theme": {"paper": "#f4f1e9", "ink": "#263236", "accent": "#b7623f", "font": "system"}, "assets": {"dot": png, "torn": "data:image/png;base64,AAAA"},
               "slides": [
                   slide("sound", "Sound", [t("sound-text", 100, "Nothing is wrong on this slide"), g("sound-graphic", 900, "A drawing", "<p>drawn</p>"), pic("sound-pic", 1250, "dot", "A dot")]),
                   slide("outside", "Outside", [t("outside-text", 100, "Pushed out of the slide")]),
                   slide("cut", "Cut", [t("cut-text", 100, "These words are far too many for the small box they were given. " * 4)]),
                   slide("untitled", " ", [t("untitled-text", 100, "A slide with no title")]),
                   slide("graphics", "Graphics", [g("throws", 100, "Throws", "<p>before</p><script>plantedFault()</script>"), g("empty", 500, "Empty", "<div></div><script>var nothing = 0;</script>"),
                                                  g("nameless", 900, "", "<p>fine</p>")]),
                   slide("hanging", "Hanging", [g("hangs", 100, "Hangs", "<p>busy</p><script>while(1){}</script>")]),
                   slide("pictures", "Pictures", [pic("torn-pic", 100, "torn", "A torn picture"), pic("mute-pic", 500, "dot", "")]),
                   slide("steps", "Steps", [t("steps-text", 100, "Visible at once"), t("ghost", 300, "  ", reveal=1)], stepNotes={"5": "Never shown."})]}
    tamper = {"load": "document.head.insertAdjacentHTML('beforeend','<style>.stage[aria-label=\"Outside\"] .block[data-el-id=outside-text]{left:-60px!important}</style>');"
                      "setTimeout(()=>{throw new Error('planted page error')},0)",
              "overview": "document.querySelector('#overview-list .overview-card:last-child').remove()"}
    expect = {"text-cut:cut/cut-text", "outside-canvas:outside/outside-text", "no-title:untitled/-", "graphic-error:graphics/throws", "graphic-empty:graphics/empty",
              "graphic-no-title:graphics/nameless", "graphic-hangs:hanging/hangs", "image-broken:pictures/torn-pic", "image-no-description:pictures/mute-pic",
              "empty-step:steps/ghost", "step-note-orphan:steps/step-5", "page-error:-/-", "overview-broken:-/-"}
    return project, tamper, expect


def run(project: dict | None, args, player_html) -> int:
    """The qa command. Ends with 0 for PASS, 1 for FAIL, 2 for NOT_RUN."""
    started = time.time()
    sys.stdout.reconfigure(errors="replace")
    report_path = Path(args.report) if args.report else None
    if report_path and report_path.exists():
        # a new report may replace the last one, and nothing else: a mistyped name must not cost the project
        try:
            old = json.loads(report_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            old = None
        if not (isinstance(old, dict) and "result" in old and "findings" in old and "scope" in old):
            raise ValueError(f"{report_path} exists and is not a qa report; choose another name for the report")
    allow = {}
    if args.allow:
        allow = json.loads(Path(args.allow).read_text(encoding="utf-8"))
        if not isinstance(allow, dict):
            raise ValueError("The list of exceptions must be a JSON object: finding -> reason")
        for key, reason in allow.items():
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError(f"The exception '{key}' needs a reason")
            if str(key).split(":")[0] in NEVER_ALLOW:
                raise ValueError(f"The exception '{key}' cannot be excused: it is a fault in the presentation's own machinery, or a place the check could not look")
    tamper = expect = None
    if args.selftest:
        project, tamper, expect = selftest_project()
    found = _Findings(project)
    data_findings(project, found)
    exe, browser, states = find_browser(str(args.browser) if args.browser else None), None, 0
    missing = None if exe else ("No browser at " + str(args.browser) if args.browser else "No Chrome, Edge or Chromium was found on this computer")
    if exe:
        folder = Path(tempfile.mkdtemp(prefix="conductmos-qa-page-"))
        try:
            page = folder / "presentation.html"
            page.write_text(player_html(project), encoding="utf-8", newline="\n")
            shots = Path(args.shots) if args.shots else None
            if shots:
                shots.mkdir(parents=True, exist_ok=True)
                for old_still in shots.iterdir():   # only the check's own stills: one of a slide that is gone would mislead
                    if STILL.fullmatch(old_still.name):
                        old_still.unlink()
            browser, states = rendered_findings(project, page, exe, found, shots, tamper)
        except NoBrowser as exc:
            missing = str(exc)
        except (EOFError, OSError, RuntimeError) as exc:
            missing = f"the browser stopped answering before the check was done ({type(exc).__name__}: {exc})"[:300]
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    findings = [f for f in found.list() if f["key"] not in allow]
    allowed = [dict(f, reason=allow[f["key"]]) for f in found.list() if f["key"] in allow]
    report = {"result": "NOT_RUN" if missing else "FAIL" if findings else "PASS",
              "scope": "Only what the project file itself shows; the presentation was not checked as drawn" if missing else
                       SCOPE.format(browser=browser, sizes=" and ".join(f"{w}x{h}" for _, w, h in SIZES)),
              "browser": browser, "sizes": [list(s) for s in SIZES], "slides": len(project["slides"]), "states": states,
              "findings": findings, "allowed": allowed,
              "unused": [] if missing else sorted(set(allow) - set(found.by_key)),   # without a browser nobody knows which exceptions are unused
              "seconds": round(time.time() - started, 1)}
    if missing:
        report["missing"] = missing
    if args.selftest:
        got = set(found.by_key)
        report["selftest"] = {"planted": sorted(k.split(":")[0] for k in expect), "missed": sorted(expect - got), "unexpected": sorted(got - expect), "not_planted": NOT_PLANTED}
        if not missing:
            report["result"] = "PASS" if got == expect else "FAIL"
    for f in findings if not args.selftest else []:
        place = f'slide {f["slide"]} "{_short(f["title"], 30)}"' if f["slide"] else "the presentation"
        print(f'FAIL {place} | {f["element"] or "-"} | {f["kind"]} | {f["what"]}' + (f' [{", ".join(f["sizes"])}]' if f["sizes"] else ""))
    for f in allowed:
        print(f'allowed {f["key"]} | {f["reason"]}')
    for key in report["unused"]:
        print(f"unused exception {key}")
    if args.selftest and not missing:
        s = report["selftest"]
        print(f'self-test: planted {len(s["planted"])} kinds of fault, missed {len(s["missed"])}, unexpected {len(s["unexpected"])}')
        for key in s["missed"]:
            print("MISSED " + key)
        for key in s["unexpected"]:
            print("UNEXPECTED " + key)
    if report_path:
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    line = {k: report[k] for k in ("result", "scope", "slides", "states", "browser")}
    line.update(findings=len(findings), allowed=len(allowed), report=str(report_path) if report_path else None)
    if missing:
        line["missing"] = missing
    print(json.dumps(line))
    return {"PASS": 0, "FAIL": 1, "NOT_RUN": 2}[report["result"]]

"""One local Studio project. The CLI supplies the only filesystem paths."""
import argparse
import copy
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
import time

from conductmos import MAX_BYTES, ROOT, load_project, validate_project

HISTORY_LIMIT = 30
RECEIPT_LIMIT = 128
PAIR_SECONDS = 3600
PATCH_BYTES = 256 * 1024
MAX_STATE_BYTES = 4 * MAX_BYTES
OP_ID = re.compile(r"[A-Za-z0-9_-]{1,100}\Z")
PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25")


class StudioError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


@contextmanager
def state_owner(path):
    """Hold an OS lock across all requests. The OS releases it on process exit."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_name(path.name + ".lock")
    with lock_path.open("a+b") as file:
        try:
            if os.name == "nt":
                import msvcrt
                file.seek(0)
                msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise StudioError(409, "Cannot lock the state file. Check for another Studio using it.") from exc
        yield


def valid(project):
    try:
        json_bytes(project)
        return validate_project(project)
    except (ValueError, OSError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        raise StudioError(422, str(exc)) from None


def fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys() - set(required) - set(optional):
        raise StudioError(422, "Unexpected or missing fields")
    return value


def find(items, item_id, label):
    for item in items:
        if item["id"] == item_id:
            return item
    raise StudioError(422, f"Unknown {label} ID")


def position(value, count):
    if type(value) is not int or not 0 <= value < count:
        raise StudioError(422, "Position is outside the ordered list")
    return value


def typed_patch(project, operations):
    if not isinstance(operations, list) or not 1 <= len(operations) <= 32:
        raise StudioError(422, "Supply 1–32 typed edits")
    draft = copy.deepcopy(project)
    changes = []
    for op in operations:
        fields(op, ("op",), ("slideId", "elementId", "value", "values", "position"))
        kind = op["op"]
        if kind == "set_title":
            fields(op, ("op", "value"), ("slideId",))
            target = find(draft["slides"], op["slideId"], "slide") if "slideId" in op else draft
            target["title"] = op["value"]
        elif kind == "set_motion":
            fields(op, ("op", "values"), ("slideId", "elementId"))
            if "elementId" in op and "slideId" not in op:
                raise StudioError(422, "An element edit needs a slide ID")
            target = find(draft["slides"], op["slideId"], "slide") if "slideId" in op else draft
            if "elementId" in op:
                target = find(target["elements"], op["elementId"], "element")
            if not isinstance(op["values"], dict) or not op["values"]:
                raise StudioError(422, "Supply motion settings")
            motion = dict(target.get("motion", {}))
            for name, value in op["values"].items():
                if value is None:
                    if name not in motion:
                        raise StudioError(422, "Cannot clear an absent motion setting")
                    del motion[name]
                else:
                    motion[name] = value
            if motion:
                target["motion"] = motion
            else:
                target.pop("motion", None)
        elif kind in ("set_notes", "move_slide"):
            fields(op, ("op", "slideId", "value" if kind == "set_notes" else "position"))
            slide = find(draft["slides"], op["slideId"], "slide")
            if kind == "set_notes":
                slide["notes"] = op["value"]
            else:
                at = position(op["position"], len(draft["slides"]))
                draft["slides"].remove(slide)
                draft["slides"].insert(at, slide)
        elif kind == "add_element":
            fields(op, ("op", "slideId", "value"))
            slide = find(draft["slides"], op["slideId"], "slide")
            value = op["value"]
            if not isinstance(value, dict) or value.get("type") not in ("text", "shape") or "code" in value:
                raise StudioError(422, "AI can add editable text or shapes. Author HTML graphics in Studio.")
            allowed = {"id", "type", "x", "y", "w", "h", "opacity", "reveal", "motion"}
            allowed |= {"text", "size", "color", "font", "bold", "align"} if value["type"] == "text" else {"fill", "radius"}
            if value.keys() - allowed:
                raise StudioError(422, "Unsupported element properties")
            slide["elements"].append(copy.deepcopy(value))
        elif kind in ("set_text", "set_geometry", "move_element"):
            key = {"set_text": "value", "set_geometry": "values", "move_element": "position"}[kind]
            fields(op, ("op", "slideId", "elementId", key))
            slide = find(draft["slides"], op["slideId"], "slide")
            element = find(slide["elements"], op["elementId"], "element")
            if kind == "set_text":
                if element["type"] != "text":
                    raise StudioError(422, "The target must be editable text")
                element["text"] = op["value"]
            elif kind == "set_geometry":
                values = op["values"]
                if not isinstance(values, dict) or not values or values.keys() - {"x", "y", "w", "h", "opacity", "reveal"}:
                    raise StudioError(422, "Supply supported geometry or reveal fields")
                element.update(values)
            else:
                at = position(op["position"], len(slide["elements"]))
                slide["elements"].remove(element)
                slide["elements"].insert(at, element)
        else:
            raise StudioError(422, "Unsupported edit operation")
        changes.append({k: op[k] for k in ("op", "slideId", "elementId", "value", "values", "position") if k in op})
    return valid(draft), changes


class ProjectStore:
    def __init__(self, path, initial):
        self.path = path
        self.lock = threading.RLock()
        self.pair = None
        self.pending = None
        self.selected = None
        if path.exists():
            if path.stat().st_size > MAX_STATE_BYTES:
                raise StudioError(422, "Studio state exceeds its size limit")
            self.state = json.loads(path.read_text(encoding="utf-8"))
            fields(self.state, ("revision", "project", "undo", "redo", "history", "receipts"))
            valid(self.state["project"])
        else:
            self.state = dict(revision=0, project=valid(initial), undo=[], redo=[], history=[], receipts={})
            self.persist(self.state)

    def persist(self, state):
        raw = json_bytes(state)
        while len(raw) > MAX_STATE_BYTES and (state["undo"] or state["redo"]):
            history = state["undo"] or state["redo"]
            history.pop(0)
            raw = json_bytes(state)
        if len(raw) > MAX_STATE_BYTES:
            raise StudioError(422, "Studio history exceeds its size limit")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=self.path.parent, delete=False) as file:
            pending = Path(file.name)
            try:
                file.write(raw)
                file.flush()
                os.fsync(file.fileno())
                file.close()
                os.replace(pending, self.path)
            finally:
                file.close()
                pending.unlink(missing_ok=True)

    def metadata(self):
        self.expire()
        return dict(projectId=self.state["project"]["id"], revision=self.state["revision"],
                    paired=self.pair is not None, pending=self.pending["id"] if self.pending else None,
                    history=self.state["history"], undo=bool(self.state["undo"]), redo=bool(self.state["redo"]))

    def expire(self):
        if self.pair and time.monotonic() >= self.pair[1]:
            self.pair = self.pending = None

    def begin_pair(self):
        self.expire()
        if self.pair:
            raise StudioError(409, "Revoke the current pairing first")
        token = secrets.token_urlsafe(32)
        self.pair = (token, time.monotonic() + PAIR_SECONDS)
        return dict(token=token, expiresIn=PAIR_SECONDS, **self.metadata())

    def require_pair(self, token):
        self.expire()
        if not self.pair or not secrets.compare_digest(self.pair[0], token):
            raise StudioError(401, "Studio must pair this project first")

    def require_revision(self, expected):
        if type(expected) is not int or expected != self.state["revision"]:
            raise StudioError(409, "Revision changed. Read the current project before editing again.")

    def require_project(self, project_id):
        if project_id != self.state["project"]["id"]:
            raise StudioError(404, "This session is scoped to its paired project")

    def commit(self, body, author, operation):
        fields(body, ("projectId", "expectedRevision", "operationId"),
               ("project",) if operation == "edit" else ("proposalId",) if operation == "approve" else ())
        self.require_project(body["projectId"])
        key = body["operationId"]
        if not isinstance(key, str) or not OP_ID.fullmatch(key):
            raise StudioError(422, "Invalid operation ID")
        digest = hashlib.sha256(json_bytes([operation, body])).hexdigest()
        old = self.state["receipts"].get(key)
        if old:
            if old["digest"] != digest:
                raise StudioError(409, "Operation ID was used with different input")
            return {"committedRevision": old["revision"], "project": self.state["project"], **self.metadata()}

        self.require_revision(body["expectedRevision"])
        state = {**self.state, "undo": list(self.state["undo"]), "redo": list(self.state["redo"]),
                 "receipts": dict(self.state["receipts"])}
        current = state["project"]
        if operation == "approve":
            self.expire()
            proposal = self.pending
            if not proposal or proposal["id"] != body.get("proposalId"):
                raise StudioError(404, "Proposal is unavailable")
            self.require_revision(proposal["baseRevision"])
            project = proposal["project"]
            summary = "Applied reviewed AI proposal"
            if proposal["undo"]:
                state["undo"].pop()
                state["redo"].append(current)
                summary = "Undid last edit after review"
        elif operation == "edit":
            project = valid(body.get("project"))
            self.require_project(project["id"])
            summary = "Edited in Studio"
        else:
            stack = state[operation]
            if not stack:
                raise StudioError(409, f"Nothing to {operation}")
            project = stack.pop()
            state["redo" if operation == "undo" else "undo"].append(current)
            summary = "Undid last edit" if operation == "undo" else "Redid last edit"
        if operation == "edit" or (operation == "approve" and not proposal["undo"]):
            state["undo"].append(current)
            state["redo"].clear()

        state["undo"] = state["undo"][-HISTORY_LIMIT:]
        state["redo"] = state["redo"][-HISTORY_LIMIT:]
        state["project"] = project
        state["revision"] += 1
        state["history"] = (self.state["history"] + [dict(
            revision=state["revision"], author=author, summary=summary,
            at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )])[-HISTORY_LIMIT:]
        state["receipts"][key] = dict(digest=digest, revision=state["revision"])
        while len(state["receipts"]) > RECEIPT_LIMIT:
            del state["receipts"][next(iter(state["receipts"]))]
        self.persist(state)
        self.state = state
        self.pending = None
        return dict(committedRevision=state["revision"], project=project, **self.metadata())

    def propose(self, args, undo=False):
        fields(args, ("projectId", "expectedRevision") if undo else ("projectId", "expectedRevision", "operations"))
        self.require_project(args["projectId"])
        self.require_revision(args["expectedRevision"])
        if self.pending:
            if self.pending["request"] == (undo, args):
                return {key: self.pending[key] for key in ("id", "baseRevision", "changes", "undo")}
            raise StudioError(409, "Studio already has a proposal to review")
        if undo:
            if not self.state["undo"]:
                raise StudioError(409, "Nothing to undo")
            # A tool request previews undo. The Studio action performs the undo itself.
            project, changes = self.state["undo"][-1], [{"op": "undo"}]
        else:
            project, changes = typed_patch(self.state["project"], args["operations"])
        self.pending = dict(id=secrets.token_urlsafe(18), baseRevision=self.state["revision"],
                            changes=changes, project=project, undo=undo, request=(undo, args))
        return {key: self.pending[key] for key in ("id", "baseRevision", "changes", "undo")}

    def tool_state(self, args):
        fields(args, (), ("projectId", "slideId", "includeNotes"))
        if "projectId" in args:
            self.require_project(args["projectId"])
        if "includeNotes" in args and type(args["includeNotes"]) is not bool:
            raise StudioError(422, "includeNotes must be a boolean")
        p = self.state["project"]
        result = dict(**self.metadata(), title=p["title"], width=p["width"], height=p["height"],
                      selectedSlide=self.selected, motion=p.get("motion", {}),
                      slides=[dict(id=s["id"], title=s["title"], motion=s.get("motion", {})) for s in p["slides"]])
        if "slideId" in args:
            slide = find(p["slides"], args["slideId"], "slide")
            result["slide"] = {**result["slides"][p["slides"].index(slide)], "elements": [
                {k: v for k, v in e.items() if k in ("id", "type", "text", "title", "motion", "x", "y", "w", "h", "reveal")}
                for e in slide["elements"]
            ]}
            if args.get("includeNotes") is True:
                result["slide"]["notes"] = slide["notes"]
        return result


TOOLS = {
    "get_project_state": (
        "Read the paired deck summary and optionally one slide by ID. Notes require includeNotes. Image bytes and HTML code are omitted.",
        {"projectId": {"type": "string"}, "slideId": {"type": "string"}, "includeNotes": {"type": "boolean"}},
        [],
    ),
    "propose_edits": (
        "Preview 1–32 edits. The user reviews and applies them in Studio. Use stable IDs and the latest revision. Types: set_title, set_motion, set_notes, move_slide, add_element (text or shape), set_text, set_geometry, move_element. Positions are zero-based. For set_motion pass values such as backdrop=stream, text=cascade, wordGapMs=320. Null clears an existing override.",
        {"projectId": {"type": "string"}, "expectedRevision": {"type": "integer"}, "operations": {
            "type": "array", "minItems": 1, "maxItems": 32, "items": {
                "type": "object", "additionalProperties": False, "required": ["op"],
                "properties": {
                    "op": {"enum": ["set_title", "set_motion", "set_notes", "move_slide", "add_element", "set_text", "set_geometry", "move_element"]},
                    "slideId": {"type": "string"}, "elementId": {"type": "string"}, "position": {"type": "integer"},
                    "value": {"type": ["string", "object"]}, "values": {"type": "object"},
                },
            },
        }},
        ["projectId", "expectedRevision", "operations"],
    ),
    "undo_last_edit": (
        "Preview undo of the latest edit. The user applies the undo in Studio.",
        {"projectId": {"type": "string"}, "expectedRevision": {"type": "integer"}},
        ["projectId", "expectedRevision"],
    ),
    "get_history": ("Read recent revisions and authors for the paired project.",
                    {"projectId": {"type": "string"}}, ["projectId"]),
}


def mcp(store, request):
    if not isinstance(request, dict) or request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"), str):
        return dict(jsonrpc="2.0", id=None, error=dict(code=-32600, message="Invalid request"))
    method, call_id = request["method"], request.get("id")
    params = request.get("params", {})
    if "id" not in request:
        return None
    reply = dict(jsonrpc="2.0", id=call_id)
    if method == "initialize":
        version = params.get("protocolVersion") if isinstance(params, dict) else None
        result = dict(protocolVersion=version if version in PROTOCOLS else PROTOCOLS[-1],
                      capabilities={"tools": {}}, serverInfo={"name": "conductMOS Live Studio", "version": "0.1.0"})
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [dict(name=name, description=info[0], inputSchema=dict(
            type="object", properties=info[1], required=info[2], additionalProperties=False),
            annotations={"readOnlyHint": name in ("get_project_state", "get_history")})
            for name, info in TOOLS.items()]}
    elif method == "tools/call":
        try:
            fields(params, ("name",), ("arguments", "_meta"))
            args = params.get("arguments", {})
            if params["name"] == "get_project_state":
                data = store.tool_state(args)
            elif params["name"] == "get_history":
                fields(args, ("projectId",))
                store.require_project(args["projectId"])
                data = store.metadata()
            elif params["name"] in ("propose_edits", "undo_last_edit"):
                data = store.propose(args, undo=params["name"] == "undo_last_edit")
            else:
                raise StudioError(404, "Unknown conductMOS tool")
            result = {"content": [{"type": "text", "text": json_bytes(data).decode()}]}
        except StudioError as exc:
            data = {"error": str(exc), "status": exc.status, "revision": store.state["revision"]}
            result = {"isError": True, "content": [{"type": "text", "text": json_bytes(data).decode()}]}
    else:
        return {**reply, "error": {"code": -32601, "message": "Method not found"}}
    return {**reply, "result": result}


class StudioServer(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port, store):
        super().__init__(("127.0.0.1", port), Handler)
        self.store = store
        self.origin = f"http://127.0.0.1:{self.server_port}"
        self.token = secrets.token_urlsafe(32)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def respond(self, status, value=None, content_type="application/json"):
        data = b"" if value is None else value if isinstance(value, bytes) else json_bytes(value)
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        if data:
            self.wfile.write(data)

    def request_body(self, limit):
        if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
            raise StudioError(415, "Expected a JSON request")
        size = self.headers.get("Content-Length", "")
        if not size.isascii() or not size.isdecimal() or len(size) > 9 or not 0 < int(size) <= limit:
            raise StudioError(413, "Request size is outside the limit")
        try:
            def reject_constant(_value):
                raise ValueError("Non-finite JSON number")
            return json.loads(self.rfile.read(int(size)).decode("utf-8"), parse_constant=reject_constant)
        except (ValueError, RecursionError) as exc:
            raise StudioError(400, "Malformed JSON") from exc

    def handle_route(self, is_post):
        if self.headers.get_all("Host") != [self.server.origin.removeprefix("http://")]:
            raise StudioError(403, "Expected the loopback host")
        origins = self.headers.get_all("Origin", [])
        if origins and origins != [self.server.origin]:
            raise StudioError(403, "Cross-origin request refused")
        path = self.path
        if not is_post and path == "/":
            page = (ROOT / "conductMOS.html").read_text(encoding="utf-8")
            page = page.replace("connect-src 'none'", "connect-src 'self'", 1)
            page = page.replace("<body>", "<body data-live-studio>", 1)
            end = page.rindex("</body>")
            page = page[:end] + '<script src="/live-studio.js"></script>' + page[end:]
            page = page.replace("script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline'", 1)
            page = page.replace("frame-src 'self'", "frame-src 'self' blob:", 1)
            self.respond(200, page.encode(), "text/html; charset=utf-8")
            return
        if not is_post and path == "/live-studio.js":
            self.respond(200, (ROOT / "live-studio.js").read_bytes(), "text/javascript; charset=utf-8")
            return
        if not is_post and path == "/mcp":
            raise StudioError(405, "Use MCP JSON over POST")
        if not is_post or (not path.startswith("/api/") and path != "/mcp"):
            raise StudioError(404, "Route not found")
        auth = self.headers.get_all("Authorization", [])
        token = auth[0][7:] if len(auth) == 1 and auth[0].startswith("Bearer ") else ""
        if not token or not token.isascii():
            raise StudioError(401, "A session token is required")

        store = self.server.store
        if path == "/mcp":
            with store.lock:
                store.require_pair(token)
            request = self.request_body(PATCH_BYTES)
            with store.lock:
                store.require_pair(token)
                result = mcp(store, request)
        else:
            if origins != [self.server.origin] or not secrets.compare_digest(self.server.token, token):
                raise StudioError(403, "Studio session required")
            args = self.request_body(MAX_BYTES + 8192 if path == "/api/edit" else 8192)
            with store.lock:
                result = self.studio(store, path, args)
        self.respond(202 if result is None else 200, result)

    def studio(self, store, path, args):
        if path == "/api/state":
            fields(args, (), ("knownRevision", "knownProposal", "selectedSlide"))
            if "selectedSlide" in args:
                selected = args["selectedSlide"]
                if any(s["id"] == selected for s in store.state["project"]["slides"]):
                    store.selected = selected
            result = store.metadata()
            if args.get("knownRevision") != result["revision"]:
                result["project"] = store.state["project"]
            if store.pending and args.get("knownProposal") != store.pending["id"]:
                result["proposal"] = {key: store.pending[key] for key in ("id", "baseRevision", "changes", "project")}
            return result
        if path in ("/api/pair", "/api/revoke"):
            fields(args, ("projectId",))
            store.require_project(args["projectId"])
            if path.endswith("/pair"):
                return store.begin_pair()
            store.pair = store.pending = None
            return store.metadata()
        if path == "/api/reject":
            fields(args, ("projectId", "proposalId"))
            store.require_project(args["projectId"])
            if not store.pending or store.pending["id"] != args["proposalId"]:
                raise StudioError(404, "Proposal is unavailable")
            store.pending = None
            return store.metadata()
        if path in ("/api/edit", "/api/undo", "/api/redo", "/api/approve"):
            operation = path.split("/")[-1]
            return store.commit(args, "AI" if operation == "approve" else "Studio", operation)
        raise StudioError(404, "Route not found")

    def dispatch(self, is_post):
        self.connection.settimeout(10)
        try:
            self.handle_route(is_post)
        except StudioError as exc:
            self.respond(exc.status, {"error": str(exc)})
        except (TimeoutError, ConnectionError):
            return
        except (OSError, ValueError, TypeError, OverflowError, RecursionError):
            self.respond(500, {"error": "Studio could not finish the request"})

    def do_GET(self):
        self.dispatch(False)

    def do_POST(self):
        self.dispatch(True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Editable conductMOS JSON, used only to initialise a new state file")
    parser.add_argument("--state", type=Path, required=True, help="Separate durable Studio state file")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    args.state = args.state.resolve()
    if args.state == args.project.resolve():
        parser.error("The state must have a separate path from the input project")
    if args.state.with_name(args.state.name + ".lock") == args.project.resolve():
        parser.error("The input project cannot be the Studio state lock")
    if args.state.exists() and not args.state.is_file():
        parser.error("State must be a file")
    try:
        with state_owner(args.state), StudioServer(args.port, ProjectStore(
            args.state, None if args.state.exists() else load_project(args.project)
        )) as server:
            print("Open the following private URL in a browser on this computer.", flush=True)
            print(f"{server.origin}/#live={server.token}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (StudioError, OSError, ValueError) as exc:
        parser.exit(1, f"conductMOS Live Studio: {exc}\n")


if __name__ == "__main__":
    main()

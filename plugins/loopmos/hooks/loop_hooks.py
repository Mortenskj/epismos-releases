"""loopMOS lifecycle hooks. Stdlib only.

UserPromptSubmit conservatively detects explicit loop syntax and stores a small
per-session active ticket under PLUGIN_DATA. Stop checks the active ticket and
may request at most one automatic continuation across turn boundaries.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from uuid import uuid4
from datetime import datetime, timezone
from pathlib import Path

MAX_AUTO_LOOPS = 20


def env(name):
    # Codex sets PLUGIN_*; Claude Code sets CLAUDE_PLUGIN_*.
    return os.environ.get(name) or os.environ.get("CLAUDE_" + name)


def now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def safe_component(value) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", str(value or "unknown"))[:160]


def controller_path() -> Path:
    root = env("PLUGIN_ROOT")
    if not root:
        raise RuntimeError("PLUGIN_ROOT unavailable")
    return Path(root) / "skills" / "loop-executor" / "scripts" / "loop_control.py"


def controller_module():
    path = controller_path()
    spec = importlib.util.spec_from_file_location("loopmos_controller_runtime", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load loopMOS controller")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def session_dir(data_root: Path, session_id) -> Path:
    return data_root / "tickets" / safe_component(session_id)


def ticket_path(data_root: Path, session_id, turn_id) -> Path:
    # Hosts may omit turn_id; never overwrite an earlier resumable ticket.
    path = session_dir(data_root, session_id) / f"{safe_component(turn_id or uuid4().hex)}.json"
    if path.exists():
        path = path.with_name(f"{path.stem}-{uuid4().hex}.json")
    return path


def active_path(data_root: Path, session_id) -> Path:
    return session_dir(data_root, session_id) / "active.json"


def set_active(data_root: Path, session_id, ticket: Path):
    write_json(active_path(data_root, session_id), {
        "kind": "loopmos-active-ticket",
        "version": "0.2",
        "ticket_path": str(ticket.resolve()),
        "updated_utc": now(),
    })


def get_active_ticket(data_root: Path, session_id) -> Path | None:
    ap = active_path(data_root, session_id)
    if not ap.is_file():
        return None
    try:
        obj = json.loads(ap.read_text(encoding="utf-8"))
        if obj.get("kind") != "loopmos-active-ticket":
            return None
        ticket = Path(obj["ticket_path"]).resolve()
    except (ValueError, OSError, TypeError, KeyError, AttributeError):
        return None  # a damaged pointer must not break every later prompt in the session
    root = data_root.resolve()
    if not ticket.is_relative_to(root) or not ticket.is_file():
        return None
    return ticket


def retire_active(data_root: Path, session_id):
    ap = active_path(data_root, session_id)
    try:
        ap.unlink()
    except FileNotFoundError:
        pass


def mark_ticket(path: Path, status: str, **extra):
    ticket = json.loads(path.read_text(encoding="utf-8"))
    ticket.update({"status": status, "updated_utc": now(), **extra})
    write_json(path, ticket)
    return ticket


def sandbox_state_path(payload, ticket: Path) -> Path | None:
    """Where a sandboxed controller must keep its state so that Stop can find it.

    Codex' sandbox cannot write PLUGIN_DATA, so the controller cannot put
    state_path in the ticket there. Claude Code has no PLUGIN_DATA of that name
    and its tickets stay writable, so nothing changes for it.
    """
    cwd = payload.get("cwd")
    if not os.environ.get("PLUGIN_DATA") or not isinstance(cwd, str) or not Path(cwd).is_absolute():
        return None
    return Path(cwd) / ".loopmos" / ticket.stem / "state.json"


def attach_sandbox_state(ticket: dict, path: Path):
    """Attach the agreed state file when the ticket itself could not be updated."""
    expected = ticket.get("expected_state_path")
    if ticket.get("state_path") or not expected:
        return
    try:
        owner = json.loads(Path(expected).read_text(encoding="utf-8")).get("ticket_path")
        if owner and Path(owner).resolve() == path.resolve():
            ticket["state_path"] = str(Path(expected).resolve())
    except (ValueError, OSError, TypeError, AttributeError):
        pass  # no run there, or not this ticket's run: the ordinary guard decides


def handle_submit(payload):
    data = env("PLUGIN_DATA")
    if data:
        data_root = Path(data)
        previous = get_active_ticket(data_root, payload.get("session_id"))
        try:
            if previous is not None:
                old = json.loads(previous.read_text(encoding="utf-8"))
                if old.get("status") not in {"COMPLETE", "PARTIAL", "INTERRUPTED", "SUPERSEDED"}:
                    mark_ticket(previous, "SUPERSEDED", superseded_by_turn_id=payload.get("turn_id"))
        except (ValueError, OSError, AttributeError):
            pass
        # A new user submission is a task boundary, even without Interrupt.
        # Retire only the guard; keep tickets and ledgers for explicit resume.
        try:
            retire_active(data_root, payload.get("session_id"))
        except OSError:
            pass
    prompt = payload.get("prompt") or ""
    found = controller_module().extract_directives(prompt)
    if not found:
        return None
    if len(found) > 1:
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
            "loopMOS detected multiple explicit loop directives. Use loop-executor to resolve their semantic scope. Do not silently choose one, multiply them, or create a single aggregate run unless the user clearly requested that structure."}}
    n = found[0]["count"]
    raw = found[0]["raw"]
    if n < 1:
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
            "loopMOS detected a non-positive loop count. Treat it as an invalid execution budget rather than completed work."}}
    if n > MAX_AUTO_LOOPS:
        return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
            f"loopMOS detected {n} requested loops, above the {MAX_AUTO_LOOPS}-loop per-ledger cap. Use loop-executor and explicit <=20-loop chunks while preserving the total requested budget."}}
    ticket = state = None
    if data:
        data_root = Path(data)
        ticket = ticket_path(data_root, payload.get("session_id"), payload.get("turn_id"))
        state = sandbox_state_path(payload, ticket)
        try:
            write_json(ticket, {
                "kind": "loopmos-ticket", "version": "0.2", "status": "DETECTED",
                "requested_loops": n, "matched": raw, "created_utc": now(),
                "prompt_sha256": hashlib.sha256(prompt.encode("utf-8", "replace")).hexdigest(),
                "session_id": payload.get("session_id"), "origin_turn_id": payload.get("turn_id"),
                "guard_continuations": 0,
                **({"expected_state_path": str(state)} if state else {}),
            })
            set_active(data_root, payload.get("session_id"), ticket)
        except OSError:
            ticket = None  # the order still stands; only the ticket is missing
    try:
        ctrl = controller_path()
    except Exception:
        ctrl = None
    if ticket and ctrl:
        where = f"Keep the controller state in exactly {state} (create that run folder)" if state else "Create a dedicated run folder"
        suffix = (f" Ticket: {ticket}. Controller: {ctrl}. {where}, initialize with "
                  f"--loops {n} --ticket {ticket}, then freeze and record every iteration.")
    elif ticket:
        suffix = f" Ticket: {ticket}. Initialize the bundled controller with --loops {n} --ticket {ticket}."
    else:
        suffix = " No writable PLUGIN_DATA ticket was available; use the portable controller/inline fallback."
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext":
        f"loopMOS detected an explicit execution budget of {n} loops. Activate loop-executor; N is work, not prose. Close exactly {n} execute→freeze→evaluate→feedback iterations or report honest partial status.{suffix}"}}


def validated_controller_status(ticket):
    """Return the ledger-derived run status when a controller state is attached.

    A ticket is a routing hint, not completion evidence. COMPLETE/PARTIAL are
    trusted only after the bundled controller revalidates its frozen ledger and
    referenced artifacts. Hook-only lifecycle states remain local ticket states.
    """
    state_value = ticket.get("state_path")
    if not state_value:
        return None
    state_path = Path(state_value).resolve()
    data = env("PLUGIN_DATA")
    if data:
        # Runs may live outside PLUGIN_DATA, so do not confine state_path there.
        # The controller itself confines all artifacts/evidence to the run folder.
        pass
    ctrl = controller_module()
    state = ctrl.load(state_path)
    status = ctrl.status_data(state_path, state)
    if status.get("requested_loops") != ticket.get("requested_loops"):
        raise ValueError("ticket/controller loop count mismatch")
    ticket_run = ticket.get("run_id")
    if ticket_run and status.get("run_id") != ticket_run:
        raise ValueError("ticket/controller run id mismatch")
    return status


def handle_stop(payload):
    data = env("PLUGIN_DATA")
    if not data:
        return None
    data_root = Path(data)
    path = get_active_ticket(data_root, payload.get("session_id"))
    if path is None:
        if not active_path(data_root, payload.get("session_id")).is_file():
            return None
        retire_active(data_root, payload.get("session_id"))
        return {"systemMessage": "loopMOS active ticket could not be read; do not claim hook-verified completion."}
    try:
        ticket = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        retire_active(data_root, payload.get("session_id"))
        return {"systemMessage": "loopMOS active ticket could not be read; do not claim hook-verified completion."}
    status = ticket.get("status")
    if status in {"INTERRUPTED", "SUPERSEDED"}:
        retire_active(data_root, payload.get("session_id"))
        return None
    attach_sandbox_state(ticket, path)
    try:
        ledger = validated_controller_status(ticket)
    except Exception:
        ledger = None
        validation_failed = bool(ticket.get("state_path"))
    else:
        validation_failed = False
    if ledger and ledger.get("status") == "COMPLETE":
        mark_ticket(path, "COMPLETE", closed=ledger.get("closed"), executed=ledger.get("executed"),
                    run_id=ledger.get("run_id"), ledger_validated_utc=now())
        retire_active(data_root, payload.get("session_id"))
        return None
    if ledger and ledger.get("status") == "PARTIAL":
        mark_ticket(path, "PARTIAL", closed=ledger.get("closed"), executed=ledger.get("executed"),
                    run_id=ledger.get("run_id"), ledger_validated_utc=now())
        retire_active(data_root, payload.get("session_id"))
        return {"systemMessage": "loopMOS controller validated PARTIAL. Do not claim COMPLETE; report the recorded block."}
    if status in {"COMPLETE", "PARTIAL"} and ledger is None:
        # A terminal ticket without a valid ledger is not completion evidence.
        status = "UNVERIFIED"
    used = int(ticket.get("guard_continuations") or 0)
    if used >= 1 or payload.get("stop_hook_active"):
        retire_active(data_root, payload.get("session_id"))
        suffix = " Controller integrity validation failed." if validation_failed else ""
        return {"systemMessage": "loopMOS run remains incomplete or unverified after its one automatic continuation. Do not claim COMPLETE; report the controller's true state." + suffix}
    ticket["guard_continuations"] = used + 1
    ticket["updated_utc"] = now()
    write_json(path, ticket)
    return {"decision": "block", "reason":
        f"Continue the pending loopMOS run using ticket {path}. Close the remaining controller iterations, or record a concrete block and report PARTIAL. Do not claim completion from prose alone."}


def handle_interrupt(payload):
    data = env("PLUGIN_DATA")
    if not data:
        return None
    data_root = Path(data)
    path = get_active_ticket(data_root, payload.get("session_id"))
    if path is None:
        return None
    try:
        ticket = json.loads(path.read_text(encoding="utf-8"))
        if ticket.get("status") not in {"COMPLETE", "PARTIAL", "SUPERSEDED"}:
            mark_ticket(path, "INTERRUPTED", interrupted_turn_id=payload.get("turn_id"))
    finally:
        retire_active(data_root, payload.get("session_id"))
    return {"systemMessage": "loopMOS marked the active run interrupted; its ledger remains available for explicit resume, but the ticket will not affect later unrelated turns."}


def main():
    # Windows defaults to cp1252, which cannot carry the non-ASCII prompts or messages.
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        payload = json.load(sys.stdin)
        event = payload.get("hook_event_name")
        result = (handle_submit(payload) if event == "UserPromptSubmit" else
                  handle_stop(payload) if event == "Stop" else
                  handle_interrupt(payload) if event == "Interrupt" else None)
        if result is not None:
            print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        print(json.dumps({"systemMessage": f"loopMOS hook error: {type(exc).__name__}"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

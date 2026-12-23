"""loopMOS bounded loop controller v0.2.

Enforces count, ordering, frozen artifact integrity, declared feedback
application, criteria coverage, and optional lifecycle-hook ticket sync.
It does not call a model and cannot prove qualitative judgments are correct.
Stdlib only.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.2"
MAX_LOOPS = 20
MAX_FILE_BYTES = 64 * 1024 * 1024
VALID_CHECKS = {"PASS", "FAIL", "UNKNOWN", "NOT_RUN"}


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def require(cond: bool, msg: str):
    if not cond:
        raise ValueError(msg)


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_text(value: str) -> str:
    return sha_bytes(value.encode("utf-8"))


def canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def read_json(path: Path):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            require(key not in out, f"duplicate JSON key: {key}")
            out[key] = value
        return out
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def write_json(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def normalize_criteria(value):
    if value is None:
        return {}
    if isinstance(value, list):
        require(all(text(x) for x in value), "criteria list must contain non-empty strings")
        return {f"C{i:03d}": item for i, item in enumerate(value, start=1)}
    require(isinstance(value, dict) and all(text(k) and text(v) for k, v in value.items()),
            "criteria must be a list of strings or ID->text mapping")
    return dict(value)


def context_guard(state_path, operation, recovery_receipt=None):
    spec = importlib.util.spec_from_file_location("loopmos_context", Path(__file__).with_name("run_context.py"))
    context = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(context)
    context.guard(state_path.resolve(), operation, recovery_receipt)


def base_dir(state_path: Path) -> Path:
    return state_path.resolve().parent


def file_ref(state_path: Path, path_value) -> dict:
    require(text(str(path_value)) if path_value is not None else False, "file path required")
    path = Path(path_value)
    root = base_dir(state_path)
    resolved = (path if path.is_absolute() else root / path).resolve()
    require(resolved.is_relative_to(root), "artifact/evidence must stay inside the run folder")
    require(resolved != state_path.resolve(), "state file cannot be artifact/evidence")
    require(resolved.is_file(), f"file missing: {resolved}")
    require(resolved.stat().st_size <= MAX_FILE_BYTES, f"file exceeds {MAX_FILE_BYTES} byte controller limit: {resolved}")
    return {"path": resolved.relative_to(root).as_posix(), "sha256": sha_bytes(resolved.read_bytes())}


def verify_ref(state_path: Path, ref: dict):
    require(isinstance(ref, dict) and text(ref.get("path")) and text(ref.get("sha256")), "invalid file reference")
    require(file_ref(state_path, ref["path"]) == ref, f"frozen file changed: {ref.get('path')}")


def ticket_file(path_value) -> Path | None:
    if not path_value:
        return None
    p = Path(path_value).resolve()
    require(p.is_file(), "ticket file missing")
    data_root = os.environ.get("PLUGIN_DATA") or os.environ.get("CLAUDE_PLUGIN_DATA")
    if data_root:
        require(p.is_relative_to(Path(data_root).resolve()), "ticket must stay inside PLUGIN_DATA")
    ticket = read_json(p)
    require(ticket.get("kind") == "loopmos-ticket", "not a loopMOS ticket")
    require(str(ticket.get("version", "")).startswith("0.2"), "unsupported ticket version")
    return p


def sync_ticket(state_path: Path, state: dict):
    raw = state.get("ticket_path")
    if not raw:
        return
    try:
        p = ticket_file(raw)
        ticket = read_json(p)
        require(ticket.get("requested_loops") == state["frozen"]["requested_loops"], "ticket loop count mismatch")
        st = status_data(state_path, state)
        ticket.update({
            "status": st["status"],
            "run_id": state["frozen"]["run_id"],
            "state_path": str(state_path.resolve()),
            "closed": st["closed"],
            "executed": st["executed"],
            "updated_utc": now(),
        })
        write_json(p, ticket)
    except (ValueError, OSError, json.JSONDecodeError):
        # The ledger remains authoritative even if the optional host ticket vanishes.
        state["ticket_sync_error"] = True


def clean_prompt(value: str) -> str:
    value = re.sub(r"```.*?```", " ", value, flags=re.S)
    value = re.sub(r"`[^`\n]*`", " ", value)
    value = re.sub(r'["“][^"”\n]*["”]', " ", value)
    value = re.sub(r"'[^'\n]*'", " ", value)
    lines = []
    for line in value.splitlines():
        lines.append("" if line.lstrip().startswith(">") else line)
    return "\n".join(lines)


def extract_directives(value: str):
    s = clean_prompt(value)
    found = []
    for pattern in (
        r"\b(?:loop|loops)\s*(?:x|×)\s*(\d{1,4})\b",
        r"\b(?:run|kør)\s+(\d{1,4})\s+loops?\b",
        r"\bloop\s+(\d{1,4})\s+gange\b",
    ):
        for m in re.finditer(pattern, s, flags=re.I):
            found.append({"start": m.start(), "count": int(m.group(1)), "raw": m.group(0)})
    for m in re.finditer(r"(?im)^\s*(\d{1,4})\s+loops?\s*[.!]?\s*$", s):
        found.append({"start": m.start(), "count": int(m.group(1)), "raw": m.group(0).strip()})
    dedup = {}
    for item in found:
        dedup[(item["start"], item["count"])] = item
    return sorted(dedup.values(), key=lambda x: x["start"])


def init(state_path: Path, brief_path: Path, loops: int, ticket_path: str | None = None):
    require(type(loops) is int and 1 <= loops <= MAX_LOOPS, f"loops must be 1..{MAX_LOOPS}")
    require(not state_path.exists(), "state already exists; resume instead of overwrite")
    brief = read_json(brief_path)
    require(text(brief.get("task")), "brief.task required")
    require(text(brief.get("objective")), "brief.objective required")
    constraints = brief.get("constraints", [])
    require(isinstance(constraints, list) and all(text(x) for x in constraints), "constraints must be strings")
    criteria = normalize_criteria(brief.get("criteria", []))
    policy = brief.get("policy", "generic")
    require(policy in {"generic", "domain_defined"}, "policy must be generic or domain_defined")
    context = brief.get("context_mode", "shared")
    require(context in {"shared", "separate"}, "context_mode must be shared or separate")
    loop_unit = brief.get("loop_unit")
    if loop_unit is not None:
        require(text(loop_unit), "loop_unit must be non-empty when supplied")
    frozen = {
        "run_id": str(uuid.uuid4()),
        "requested_loops": loops,
        "task": brief["task"],
        "objective": brief["objective"],
        "constraints": constraints,
        "criteria": criteria,
        "policy": policy,
        "context_mode": context,
        "loop_unit": loop_unit,
    }
    if "context_required" in brief:
        require(type(brief["context_required"]) is bool, "context_required must be boolean")
        frozen["context_required"] = brief["context_required"]
    ticket = ticket_file(ticket_path) if ticket_path else None
    if ticket:
        t = read_json(ticket)
        require(t.get("requested_loops") == loops, "ticket loop count does not match --loops")
    state = {
        "version": VERSION,
        "created_utc": now(),
        "frozen": frozen,
        "frozen_sha256": sha_bytes(canonical(frozen)),
        "rows": [],
        "pending": None,
        "ticket_path": str(ticket) if ticket else None,
    }
    state_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(state_path, state)
    sync_ticket(state_path, state)
    if state.get("ticket_sync_error"):
        write_json(state_path, state)
    return status(state_path)


def load(state_path: Path):
    state = read_json(state_path)
    return validate_loaded(state_path, state)


def validate_loaded(state_path: Path, state: dict):
    """Validate a proposed recovery state before changing persisted bytes."""
    require(state.get("version") == VERSION, "unsupported controller state version")
    frozen = state.get("frozen")
    require(isinstance(frozen, dict), "frozen config missing")
    require(sha_bytes(canonical(frozen)) == state.get("frozen_sha256"), "frozen run state changed")
    rows = state.get("rows")
    require(isinstance(rows, list), "rows missing")
    requested = frozen["requested_loops"]
    require(len(rows) <= requested, "too many loop rows")
    prev_feedback = None
    prior_not_run = False
    for i, row in enumerate(rows, start=1):
        require(row.get("iteration") == i, "iteration order changed")
        require(row.get("status") in {"EXECUTED", "NOT_RUN"}, "invalid row status")
        verify_ref(state_path, row["receipt"])
        receipt = read_json(base_dir(state_path) / row["receipt"]["path"])
        require(receipt.get("iteration") == i and receipt.get("status") == row["status"], "row/receipt mismatch")
        if row["status"] == "EXECUTED":
            require(not prior_not_run, "EXECUTED cannot follow a NOT_RUN predecessor")
            if "run_id" in receipt:
                require(receipt["run_id"] == frozen["run_id"], "receipt run identity mismatch")
            verify_ref(state_path, row["descriptor"])
            verify_ref(state_path, row["artifact"])
            require(receipt.get("artifact_sha256") == row["artifact"]["sha256"], "receipt artifact mismatch")
            require(text(receipt.get("evaluation")) and text(receipt.get("feedback")), "evaluation/feedback missing")
            require(receipt.get("feedback_digest") == sha_text(receipt["feedback"]), "feedback digest mismatch")
            require(row.get("feedback_digest") == receipt["feedback_digest"], "row feedback digest mismatch")
            checks = receipt.get("criteria", {})
            require(set(checks) == set(frozen["criteria"]), "criteria coverage mismatch")
            for cid, check in checks.items():
                require(isinstance(check, dict) and check.get("status") in VALID_CHECKS and text(check.get("detail")), f"invalid check {cid}")
                if check.get("evidence"):
                    verify_ref(state_path, check["evidence"])
            descriptor = read_json(base_dir(state_path) / row["descriptor"]["path"])
            if i > 1:
                require(descriptor.get("feedback_used") == prev_feedback, "feedback chain broken")
                require(text(descriptor.get("feedback_application")), "feedback_application missing")
            prev_feedback = receipt["feedback_digest"]
        else:
            require(text(receipt.get("reason")), "NOT_RUN reason missing")
            prior_not_run = True
    pending = state.get("pending")
    if pending is not None:
        require(len(rows) < requested, "pending artifact after final row")
        require(pending.get("iteration") == len(rows) + 1, "pending iteration mismatch")
        verify_ref(state_path, pending["descriptor"])
        verify_ref(state_path, pending["artifact"])
    return state


def next_iteration_data(state_path: Path, state: dict):
    n = state["frozen"]["requested_loops"]
    i = len(state["rows"]) + 1
    if i > n:
        return None
    prev = state["rows"][-1] if state["rows"] else None
    return {
        "iteration": i,
        "requested_loops": n,
        "phase": "EVALUATE" if state.get("pending") else "GENERATE",
        "previous_feedback_digest": prev.get("feedback_digest") if prev and prev.get("status") == "EXECUTED" else None,
        "previous_artifact_sha256": prev.get("artifact", {}).get("sha256") if prev else None,
    }


def next_iteration(state_path: Path):
    state = load(state_path)
    return next_iteration_data(state_path, state)


def freeze(state_path: Path, descriptor_path: Path):
    state = load(state_path)
    require(state.get("pending") is None, "current iteration already frozen")
    nxt = next_iteration_data(state_path, state)
    require(nxt is not None, "run already closed")
    require(not (state["rows"] and state["rows"][-1]["status"] == "NOT_RUN"), "cannot execute after NOT_RUN predecessor")
    dref = file_ref(state_path, descriptor_path)
    descriptor = read_json(base_dir(state_path) / dref["path"])
    require(descriptor.get("iteration") == nxt["iteration"], "descriptor iteration mismatch")
    require(text(descriptor.get("artifact")), "descriptor.artifact required")
    aref = file_ref(state_path, descriptor["artifact"])
    if nxt["iteration"] > 1:
        require(descriptor.get("feedback_used") == nxt["previous_feedback_digest"], "must cite preceding feedback digest")
        require(text(descriptor.get("feedback_application")), "feedback_application required after loop 1")
    if nxt.get("previous_artifact_sha256") == aref["sha256"]:
        require(text(descriptor.get("no_change_reason")), "unchanged artifact requires no_change_reason")
    context_guard(state_path, "freeze")
    state["pending"] = {
        "iteration": nxt["iteration"],
        "descriptor": dref,
        "artifact": aref,
        "frozen_utc": now(),
    }
    write_json(state_path, state)
    sync_ticket(state_path, state)
    if state.get("ticket_sync_error"):
        write_json(state_path, state)
    return {"status": "FROZEN", **state["pending"]}


def normalize_checks(state_path: Path, frozen_criteria: dict, supplied):
    supplied = supplied or {}
    require(isinstance(supplied, dict) and set(supplied) == set(frozen_criteria), "receipt must cover every frozen criterion exactly")
    out = {}
    for cid, check in supplied.items():
        require(isinstance(check, dict), f"criterion {cid} must be an object")
        require(check.get("status") in VALID_CHECKS, f"criterion {cid} invalid status")
        require(text(check.get("detail")), f"criterion {cid} needs detail")
        item = {"status": check["status"], "detail": check["detail"]}
        if check.get("evidence"):
            item["evidence"] = file_ref(state_path, check["evidence"])
        out[cid] = item
    return out


def record(state_path: Path, receipt_path: Path):
    state = load(state_path)
    nxt = next_iteration_data(state_path, state)
    require(nxt is not None, "run already closed")
    raw = read_json(receipt_path)
    require(raw.get("iteration") == nxt["iteration"], "receipt iteration mismatch")
    outcome = raw.get("status")
    require(outcome in {"EXECUTED", "NOT_RUN"}, "status must be EXECUTED or NOT_RUN")
    receipts_dir = base_dir(state_path) / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)
    target = receipts_dir / f"R{nxt['iteration']:03d}.receipt.json"
    require(not target.exists(), "canonical receipt already exists")
    if outcome == "EXECUTED":
        require(state.get("pending") is not None, "freeze artifact before recording EXECUTED")
        require(text(raw.get("evaluation")), "evaluation required")
        require(text(raw.get("feedback")), "feedback required")
        checks = normalize_checks(state_path, state["frozen"]["criteria"], raw.get("criteria"))
        context_guard(state_path, "record")
        normalized = {
            "iteration": nxt["iteration"], "status": "EXECUTED",
            "run_id": state["frozen"]["run_id"],
            "evaluation": raw["evaluation"], "criteria": checks,
            "feedback": raw["feedback"], "feedback_digest": sha_text(raw["feedback"]),
            "artifact_sha256": state["pending"]["artifact"]["sha256"],
            "descriptor_sha256": state["pending"]["descriptor"]["sha256"],
            "recorded_utc": now(),
        }
        write_json(target, normalized)
        rref = file_ref(state_path, target)
        row = {
            "iteration": nxt["iteration"], "status": "EXECUTED",
            "descriptor": state["pending"]["descriptor"],
            "artifact": state["pending"]["artifact"],
            "receipt": rref,
            "feedback_digest": normalized["feedback_digest"],
        }
    else:
        require(text(raw.get("reason")), "NOT_RUN requires reason")
        normalized = {"iteration": nxt["iteration"], "status": "NOT_RUN", "reason": raw["reason"], "recorded_utc": now()}
        write_json(target, normalized)
        row = {"iteration": nxt["iteration"], "status": "NOT_RUN", "receipt": file_ref(state_path, target)}
        if state.get("pending"):
            row.update({"descriptor": state["pending"]["descriptor"], "artifact": state["pending"]["artifact"]})
    state["rows"].append(row)
    state["pending"] = None
    write_json(state_path, state)
    sync_ticket(state_path, state)
    if state.get("ticket_sync_error"):
        write_json(state_path, state)
    return status(state_path)


def recover(state_path: Path, iteration: int):
    """Adopt exactly one already-written bound receipt; never rerun work."""
    state = load(state_path)
    require(type(iteration) is int and 1 <= iteration <= state["frozen"]["requested_loops"],
            "recover requires an explicit valid --iteration")
    if iteration <= len(state["rows"]):
        require(state["rows"][iteration - 1]["status"] == "EXECUTED", "Cannot recover a NOT_RUN row")
        context_guard(state_path, "inspect")
        return {"recovery": "ALREADY_RECORDED", "iteration": iteration, **status_data(state_path, state)}
    pending = state.get("pending")
    require(pending is not None and iteration == len(state["rows"]) + 1 and pending["iteration"] == iteration,
            "Only the current frozen iteration can be recovered")
    target = base_dir(state_path) / "receipts" / f"R{iteration:03d}.receipt.json"
    require(not target.is_symlink(), "Recovery receipt cannot be a symlink")
    receipt_ref = file_ref(state_path, target)
    receipt = read_json(target)
    require(isinstance(receipt, dict) and receipt.get("iteration") == iteration and receipt.get("status") == "EXECUTED",
            "Recovery needs the current EXECUTED canonical receipt")
    require(receipt.get("run_id") == state["frozen"]["run_id"],
            "Recovery receipt run identity missing or mismatched; legacy orphan needs explicit reconciliation")
    require(receipt.get("artifact_sha256") == pending["artifact"]["sha256"], "Recovery artifact binding mismatch")
    require(receipt.get("descriptor_sha256") == pending["descriptor"]["sha256"], "Recovery descriptor binding mismatch")
    require(text(receipt.get("recorded_utc")), "Recovery receipt timestamp missing")
    recorded = datetime.fromisoformat(receipt["recorded_utc"])
    frozen = datetime.fromisoformat(pending["frozen_utc"])
    require(recorded.tzinfo is not None and frozen.tzinfo is not None and recorded >= frozen,
            "Recovery receipt predates candidate freeze")
    row = {"iteration": iteration, "status": "EXECUTED", "descriptor": pending["descriptor"],
           "artifact": pending["artifact"], "receipt": receipt_ref,
           "feedback_digest": receipt.get("feedback_digest")}
    proposed = {**state, "rows": [*state["rows"], row], "pending": None}
    validate_loaded(state_path, proposed)
    context_guard(state_path, "recover", target)
    # All sources, evidence and bindings were checked before this single commit.
    write_json(state_path, proposed)
    sync_ticket(state_path, proposed)
    if proposed.get("ticket_sync_error"):
        write_json(state_path, proposed)
    return {"recovery": "RECORDED_FROM_EXISTING_RECEIPT", "iteration": iteration, **status(state_path)}


def status_data(state_path: Path, state: dict):
    requested = state["frozen"]["requested_loops"]
    closed = len(state["rows"])
    executed = sum(r["status"] == "EXECUTED" for r in state["rows"])
    if closed == requested and executed == requested:
        run_status = "COMPLETE"
    elif closed == requested:
        run_status = "PARTIAL"
    else:
        run_status = "IN_PROGRESS"
    return {
        "run_id": state["frozen"]["run_id"],
        "requested_loops": requested,
        "closed": closed,
        "executed": executed,
        "status": run_status,
        "pending_frozen": bool(state.get("pending")),
        "next": next_iteration_data(state_path, state) if closed < requested else None,
        "integrity": "VALID",
        "ticket_sync": "ERROR" if state.get("ticket_sync_error") else ("ACTIVE" if state.get("ticket_path") else "NONE"),
    }


def status(state_path: Path):
    state = load(state_path)
    result = status_data(state_path, state)
    sync_ticket(state_path, state)
    if state.get("ticket_sync_error"):
        write_json(state_path, state)
        result["ticket_sync"] = "ERROR"
    return result


def audit(state_path: Path):
    state = load(state_path)
    out = status_data(state_path, state)
    out["rows"] = [{"iteration": r["iteration"], "status": r["status"], "artifact_sha256": r.get("artifact", {}).get("sha256"), "feedback_digest": r.get("feedback_digest")} for r in state["rows"]]
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=["init", "next", "freeze", "record", "recover", "status", "audit", "parse"])
    p.add_argument("state", type=Path, nargs="?")
    p.add_argument("document", type=Path, nargs="?")
    p.add_argument("--loops", type=int, default=1)
    p.add_argument("--ticket")
    p.add_argument("--text")
    p.add_argument("--iteration", type=int, help="Explicit target for recover; never executes a loop")
    a = p.parse_args()
    try:
        if a.operation == "parse":
            value = a.text if a.text is not None else sys.stdin.read()
            result = {"directives": extract_directives(value)}
        else:
            require(a.state is not None, "state path required")
            if a.operation == "init":
                require(a.document is not None, "brief document required")
                result = init(a.state, a.document, a.loops, a.ticket)
            elif a.operation == "freeze":
                require(a.document is not None, "descriptor document required")
                result = freeze(a.state, a.document)
            elif a.operation == "record":
                require(a.document is not None, "receipt document required")
                result = record(a.state, a.document)
            elif a.operation == "recover":
                require(a.document is None, "recover takes no document")
                result = recover(a.state, a.iteration)
            elif a.operation == "next":
                require(a.document is None, "next takes no document")
                result = next_iteration(a.state)
            elif a.operation == "audit":
                require(a.document is None, "audit takes no document")
                result = audit(a.state)
            else:
                require(a.document is None, "status takes no document")
                result = status(a.state)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

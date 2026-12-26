#!/usr/bin/env python3
"""Evidence-bound loopMOS context and declared-resource accounting. Stdlib only.

This is a local single-writer guard, not host telemetry or an authenticity
attestation. It never executes user-supplied code or initiates model calls.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import time

SCHEMA = "loopMOS.context.v1"
CAPS = {"loop_starts", "tool_calls", "model_calls", "helper_starts", "tokens", "elapsed_seconds", "weekly_percent"}
NOT_COUNTED = {"elapsed_seconds", "weekly_percent"}
MAX_BYTES = 4 * 1024 * 1024
MAX_LEDGER_BYTES = 64 * 1024 * 1024
HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()


def read(path, limit=MAX_BYTES):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= limit,
            f"Expected regular context/input file <={limit // 1024 ** 2}MiB")
    def unique(pairs):
        out = {}
        for key, value in pairs:
            require(key not in out, "Duplicate JSON key")
            out[key] = value
        return out
    def invalid(value):
        raise ValueError("Non-finite JSON value")
    return json.loads(path.read_bytes(), object_pairs_hook=unique, parse_constant=invalid)


def write(path, obj):
    require(not path.is_symlink(), "Refuse symlink output")
    path.parent.mkdir(parents=True, exist_ok=True)
    data = canonical(obj) + "\n"
    require(len(data.encode()) <= MAX_BYTES, "Context exceeds 4MiB")
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".context-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def contained(root, name):
    require(isinstance(name, str) and name and not Path(name).is_absolute() and "\\" not in name,
            "Source must be a relative POSIX file path")
    p = root / name
    require(root.resolve() in p.resolve().parents, "Source escapes run folder")
    require(not any(x.is_symlink() for x in [p, *p.parents] if x != root and root in x.parents),
            "Symlink source path")
    require(p.is_file() and p.stat().st_size <= 64 * 1024 * 1024, "Missing/oversized source")
    return p


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec); spec.loader.exec_module(obj)
    return obj


def ledger_view(state, recovery_receipt=None):
    """Validate using the owning controller. Do not call mutating status hooks."""
    raw = read(state, MAX_LEDGER_BYTES)
    require(isinstance(raw, dict), "Ledger must be an object")
    if raw.get("schema") == "loopMOS.goal.v1":
        # Windows opens other spellings too, but the controller's guard only knows this one.
        require(state.name == "goal-ledger.json", "Write the state file name exactly as goal-ledger.json")
        ctl = module(HERE.parents[1] / "loop-goal/scripts/goal_control.py", "context_goal")
        s = ctl.get(state.parent); c = s["config"]; rows = s["receipts"]
        feedback = rows[-1]["feedback"] if rows else None
        feedback_hash = rows[-1]["feedback_sha256"] if rows else None
        result = {"mode": "GOAL_BOUNDED", "run_id": c["run_id"], "frozen_sha256": s["config_hash"],
                  "objective": c["goal"], "constraints": c.get("constraints", []),
                  "limit": c["max_loops"], "closed": len(rows), "executed": len(rows),
                  "status": s["status"], "required": c.get("context_required", False),
                  "executed_indices": [x["i"] for x in rows]}
    elif raw.get("version") == "0.2":
        ctl = module(HERE / "loop_control.py", "context_exact")
        s = ctl.load(state); c = s["frozen"]; rows = s["rows"]
        referenced = {(state.parent / r["receipt"]["path"]).resolve() for r in rows}
        unreferenced = [p for p in (state.parent / "receipts").glob("R*.receipt.json") if p.resolve() not in referenced]
        if recovery_receipt is not None:
            allowed = state.parent / "receipts" / f"R{len(rows)+1:03d}.receipt.json"
            require(s.get("pending") and Path(recovery_receipt).resolve() == allowed.resolve()
                    and len(unreferenced) == 1 and unreferenced[0].resolve() == allowed.resolve(),
                    "Recovery requires exactly one current unreferenced canonical receipt")
        else:
            require(not unreferenced, "Ledger has an unreferenced canonical receipt; reconcile interrupted/rolled-back state before resume")
        summary = ctl.status_data(state, s)
        last = next((r for r in reversed(rows) if r["status"] == "EXECUTED"), None)
        receipt = read(state.parent / last["receipt"]["path"]) if last else {}
        feedback = receipt.get("feedback"); feedback_hash = receipt.get("feedback_digest")
        result = {"mode": "EXACT_N", "run_id": c["run_id"], "frozen_sha256": s["frozen_sha256"],
                  "objective": c["objective"], "constraints": c["constraints"],
                  "limit": c["requested_loops"], "closed": len(rows), "executed": summary["executed"],
                  "status": summary["status"], "required": c.get("context_required", False),
                  "executed_indices": [x["iteration"] for x in rows if x["status"] == "EXECUTED"]}
        if any(x["status"] == "NOT_RUN" for x in rows):
            result["status"] = "PARTIAL_BLOCKED"
    else:
        raise ValueError("Unsupported ledger")
    result.update(pending=bool(s.get("pending")), feedback=feedback, feedback_sha256=feedback_hash,
                  ledger_sha256=hashlib.sha256(state.read_bytes()).hexdigest())
    return result


def binding(state, view):
    return {"ledger": state.name, **{k: view[k] for k in ("mode", "run_id", "frozen_sha256")}}


def validate_intent(intent, view):
    require(isinstance(intent, dict), "Intent must be an object")
    for key in ("objective", "why", "original_task", "authority"):
        require(isinstance(intent.get(key), str) and intent[key].strip(), "Missing intent " + key)
    for key in ("constraints", "non_goals", "accepted_decisions"):
        require(isinstance(intent.get(key), list) and all(isinstance(x, str) and x.strip() for x in intent[key]),
                "Invalid intent " + key)
    require(intent["objective"] == view["objective"], "Intent objective differs from frozen controller objective")
    require(intent["constraints"] == view["constraints"], "Intent constraints differ from frozen controller constraints")
    return intent


def plan_usage(plan):
    require(isinstance(plan, dict), "Plan must be an object")
    keys = {"cases", "arms", "repetitions", "model_calls_per_unit", "helper_starts", "tool_calls"}
    require(set(plan) == keys, "Plan must declare cases, arms, repetitions, calls/unit, helpers and tools")
    for key, value in plan.items():
        require(type(value) is int and value >= (1 if key in {"cases", "arms", "repetitions"} else 0),
                "Invalid resource multiplier " + key)
    return {"model_calls": plan["cases"] * plan["arms"] * plan["repetitions"] * plan["model_calls_per_unit"],
            "helper_starts": plan["helper_starts"], "tool_calls": plan["tool_calls"]}


def check_budget(limits, loop_limit, plan=None):
    require(isinstance(limits, dict) and "loop_starts" in limits and set(limits) <= CAPS, "Invalid budget dimensions")
    require(all(type(v) is int and v >= 0 for v in limits.values()), "Caps must be nonnegative integers")
    require(limits["loop_starts"] >= loop_limit, "Start cap cannot underfund frozen loop limit")
    if "elapsed_seconds" in limits:
        require(limits["elapsed_seconds"] > 0, "Elapsed cap must be positive")
    if "weekly_percent" in limits:
        require(1 <= limits["weekly_percent"] <= 100, "Weekly cap must be 1..100")
    estimate = plan_usage(plan) if plan is not None else None
    if estimate is not None:
        for kind, amount in estimate.items():
            require(amount == 0 or (kind in limits and amount <= limits[kind]), "Plan exceeds/misses cap: " + kind)
    return {"limits": limits, "planned_usage": estimate, "basis": "DECLARED_NOT_HOST_METERED"}


def init(state, intent, limits, sources, plan=None):
    path = state.parent / "run-context.json"
    require(not path.exists(), "Context already exists; never reset budget on resume")
    view = ledger_view(state)
    require(view["closed"] == 0 and not view["pending"], "Attach context only before work; legacy usage is unknown")
    validate_intent(intent, view)
    check_budget(limits, view["limit"], plan)
    require(isinstance(sources, list) and sources and len(sources) == len(set(sources)), "Need unique source files")
    require(not any(contained(state.parent, name).resolve() in (state.resolve(), path.resolve()) for name in sources),
            "The run's own ledger/context changes during the run and cannot be a source")
    refs = [{"path": name, "sha256": hashlib.sha256(contained(state.parent, name).read_bytes()).hexdigest()} for name in sources]
    config = {"binding": binding(state, view), "intent": intent, "limits": limits, "sources": refs,
              "plan": plan, "created_unix": int(time.time())}
    write(path, {"schema": SCHEMA, "config": config, "config_sha256": digest(config), "events": []})
    return snapshot(state)


def load(state, recovery_receipt=None):
    data = read(state.parent / "run-context.json")
    require(isinstance(data, dict), "Context must be an object")
    require(data.get("schema") == SCHEMA and digest(data["config"]) == data.get("config_sha256"), "Context configuration changed")
    view = ledger_view(state, recovery_receipt); c = data["config"]
    require(c["binding"] == binding(state, view), "Context/controller binding changed")
    validate_intent(c["intent"], view)
    for ref in c["sources"]:
        require(hashlib.sha256(contained(state.parent, ref["path"]).read_bytes()).hexdigest() == ref["sha256"],
                "Authoritative source changed: " + ref["path"])
    usage = {k: 0 for k in c["limits"] if k not in NOT_COUNTED}
    previous = None; starts = {}; abandoned = set()
    require(isinstance(data["events"], list) and len(data["events"]) <= 100000, "Invalid event count")
    for i, event in enumerate(data["events"], 1):
        payload = {k: v for k, v in event.items() if k != "sha256"}
        require(event.get("i") == i and event.get("previous") == previous and digest(payload) == event.get("sha256"), "Resource journal changed")
        previous = event["sha256"]
        kind = event["kind"]
        if kind == "START":
            require(type(event["iteration"]) is int and 1 <= event["iteration"] <= view["closed"] + 1, "Invalid started iteration")
            starts[i] = event; usage["loop_starts"] += 1
        elif kind == "ABANDON":
            start = starts.get(event["start"])
            require(start is not None and event["start"] not in abandoned, "Invalid abandonment")
            abandoned.add(event["start"])
        elif kind in CAPS - {"loop_starts"} - NOT_COUNTED:
            require(kind in usage and type(event["amount"]) is int and event["amount"] > 0, "Invalid resource charge")
            usage[kind] += event["amount"]
        else:
            raise ValueError("Unknown resource event")
    require(all(value <= c["limits"][key] for key, value in usage.items()), "Resource cap exceeded")
    live = [e for k, e in starts.items() if k not in abandoned]
    for index in view["executed_indices"]:
        require(sum(e["iteration"] == index for e in live) == 1, "Closed loop lacks one accounted start")
    active = [e for e in live if e["iteration"] > view["closed"]]
    require(len(active) <= 1, "Overlapping active starts")
    require(not view["pending"] or active, "Frozen work lacks accounted start")
    return data, view, usage, (active[0] if active else None)


def snapshot(state, *, live_budget=True):
    data, view, used, active = load(state); c = data["config"]
    terminal = view["status"] not in {"IN_PROGRESS", "ACTIVE"}
    action = "NONE" if terminal else "EVALUATE_FROZEN" if view["pending"] else "CONTINUE_STARTED" if active else "START_NEXT"
    remaining = {k: cap - used[k] for k, cap in c["limits"].items() if k not in NOT_COUNTED}
    if action == "START_NEXT" and remaining["loop_starts"] == 0:
        action = "BUDGET_EXHAUSTED"
    result = {"binding": c["binding"], "intent": c["intent"], "sources": c["sources"],
            "context_sha256": data["config_sha256"], "journal_sha256": digest(data["events"]),
            "ledger_sha256": view["ledger_sha256"], "status": view["status"], "closed_loops": view["closed"],
            "executed_loops": view["executed"], "loop_limit": view["limit"], "started_loops": used["loop_starts"],
            "remaining": remaining, "pending_frozen": view["pending"], "active_start": active,
            "latest_feedback": view["feedback"], "latest_feedback_sha256": view["feedback_sha256"],
            "next_action": action, "verification_level": "LOCAL_LEDGER_AND_DECLARED_RESOURCES_ONLY"}
    if "weekly_percent" in c["limits"]:
        readings = [e["weekly_percent"] for e in data["events"] if "weekly_percent" in e]
        result["weekly_percent"] = {"cap": c["limits"]["weekly_percent"], "last_reading": readings[-1] if readings else None}
    return apply_elapsed_budget(data, result) if live_budget else result


def elapsed(data):
    delta = int(time.time()) - data["config"]["created_unix"]
    require(delta >= 0, "Clock moved backwards; elapsed budget unknown")
    return delta


def apply_elapsed_budget(data, result):
    """Share the same live-time projection for status and resume."""
    result = dict(result)
    cap = data["config"]["limits"].get("elapsed_seconds")
    if cap is not None:
        result["remaining_elapsed_seconds"] = max(0, cap - elapsed(data))
        if not result["remaining_elapsed_seconds"] and result["next_action"] in {"START_NEXT", "CONTINUE_STARTED"}:
            result["next_action"] = "BUDGET_EXHAUSTED"
    return result


def time_guard(data):
    cap = data["config"]["limits"].get("elapsed_seconds")
    require(cap is None or elapsed(data) < cap, "Elapsed resource budget exhausted")


def append_event(state, data, event):
    require(len(data["events"]) < 100000, "Resource journal full")
    row = {"i": len(data["events"]) + 1, "previous": data["events"][-1]["sha256"] if data["events"] else None, **event}
    row["sha256"] = digest(row); data["events"].append(row)
    write(state.parent / "run-context.json", data)
    return snapshot(state)


def start(state, reason, weekly_percent=None):
    data, view, used, active = load(state); time_guard(data)
    require(view["status"] in {"IN_PROGRESS", "ACTIVE"} and not view["pending"], "Run cannot start work")
    require(active is None, "Work already started; resume it, do not recount")
    require(used["loop_starts"] < data["config"]["limits"]["loop_starts"], "Loop start budget exhausted")
    require(isinstance(reason, str) and reason.strip(), "Start reason required")
    event = {"kind": "START", "iteration": view["closed"] + 1, "reason": reason}
    cap = data["config"]["limits"].get("weekly_percent")
    if cap is not None:
        require(type(weekly_percent) in (int, float) and 0 <= weekly_percent <= 100,
                "This run has a weekly cap: read the host's weekly usage now and give it as --weekly-percent")
        require(weekly_percent < cap, f"Weekly usage {weekly_percent} % has reached the cap of {cap} %")
        event["weekly_percent"] = weekly_percent
    return append_event(state, data, event)


def charge(state, kind, amount, reason):
    data, _, used, _ = load(state); time_guard(data)
    require(kind in CAPS - {"loop_starts"} - NOT_COUNTED and kind in used, "No declared cap for resource")
    require(type(amount) is int and amount > 0 and used[kind] + amount <= data["config"]["limits"][kind], "Resource cap would be exceeded")
    require(isinstance(reason, str) and reason.strip(), "Charge reason required")
    return append_event(state, data, {"kind": kind, "amount": amount, "reason": reason})


def abandon(state, reason):
    data, view, _, active = load(state)
    require(active and not view["pending"], "Only unfrozen started work can be abandoned; retain pending evidence")
    require(isinstance(reason, str) and reason.strip(), "Abandon reason required")
    return append_event(state, data, {"kind": "ABANDON", "start": active["i"], "reason": reason})


def guard(state, operation, recovery_receipt=None):
    """Called by both controllers before a context-managed freeze or record."""
    require(recovery_receipt is None or operation == "recover", "Receipt exception only permitted during recovery")
    view = ledger_view(state, recovery_receipt)
    if not view["required"] and not (state.parent / "run-context.json").exists():
        return  # Unmodified legacy run, never retroactively certify its budget.
    data, view, _, active = load(state, recovery_receipt)
    if operation == "inspect":
        return
    require(active and active["iteration"] == view["closed"] + 1, "Start work through run_context.py before execution")
    if operation == "freeze":
        time_guard(data)


def capsule(state, output):
    require(output.resolve() != state.resolve() and output.resolve() != (state.parent / "run-context.json").resolve(),
            "Capsule must not overwrite ledger/context")
    if output.exists():
        existing = read(output)
        require(isinstance(existing, dict) and existing.get("schema") == "loopMOS.capsule.v1", "Refuse to overwrite a non-capsule file")
    # Keep wall-clock-derived fields out of the immutable capsule comparison.
    # Otherwise elapsed time alone would invalidate an unchanged run's capsule.
    result = {"schema": "loopMOS.capsule.v1", "snapshot": snapshot(state, live_budget=False)}
    write(output, result); return result


def resume(state, capsule_file):
    saved = read(capsule_file)
    require(isinstance(saved, dict) and saved.get("schema") == "loopMOS.capsule.v1", "Unsupported capsule")
    actual = snapshot(state, live_budget=False)
    require(saved.get("snapshot") == actual, "Stale or modified capsule; rebuild from verified state")
    data, _, _, _ = load(state)
    return {"resume": "VERIFIED", **apply_elapsed_budget(data, actual)}


def main():
    if hasattr(sys.stdout, "reconfigure"):  # a Windows console code page cannot carry every character
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=["init", "start", "charge", "abandon", "status", "capsule", "resume"])
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--config", type=Path); p.add_argument("--capsule", type=Path)
    p.add_argument("--kind"); p.add_argument("--amount", type=int); p.add_argument("--reason")
    p.add_argument("--weekly-percent", type=float, help="Weekly usage of the host read just now; needed when the run has that cap")
    a = p.parse_args()
    try:
        state = a.state.absolute()
        if a.operation == "init":
            require(a.config is not None, "Config required"); c = read(a.config)
            out = init(state, c["intent"], c["limits"], c["sources"], c.get("plan"))
        elif a.operation == "start": out = start(state, a.reason, a.weekly_percent)
        elif a.operation == "charge": out = charge(state, a.kind, a.amount, a.reason)
        elif a.operation == "abandon": out = abandon(state, a.reason)
        elif a.operation == "capsule":
            require(a.capsule is not None, "Capsule path required"); out = capsule(state, a.capsule)
        elif a.operation == "resume":
            require(a.capsule is not None, "Capsule path required"); out = resume(state, a.capsule)
        else: out = snapshot(state)
        print(json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)})); return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

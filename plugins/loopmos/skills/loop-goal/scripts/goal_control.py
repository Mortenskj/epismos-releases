#!/usr/bin/env python3
"""loopMOS GOAL_BOUNDED experimental controller. Stdlib only.

Mechanically checks frozen artifacts, evidence bytes and predeclared JSON
predicates. It cannot attest that the evidence producer actually ran or that
JSON values represent reality. Never execute arbitrary test commands.
"""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

SCHEMA = "loopMOS.goal.v1"
ID = re.compile(r"^[a-zA-Z][a-zA-Z0-9_-]{0,63}$")
MAX_FILE = 16 * 1024 * 1024


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest_bytes(b):
    return hashlib.sha256(b).hexdigest()


def digest(obj):
    return digest_bytes(canonical(obj).encode("utf-8"))


def parse_json(raw):
    """Strict JSON from bytes, so files saved by Windows PowerShell (BOM, UTF-16) also work."""
    def unique(pairs):
        out = dict(pairs)
        if len(out) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return out
    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError("Non-finite JSON number")
        return number
    return json.loads(raw, object_pairs_hook=unique, parse_float=finite, parse_constant=finite)


def is_number(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def brief(observed):
    """Keep large measurements out of the ledger; the evidence file itself is sealed by its hash."""
    size = len(canonical(observed))
    return observed if size <= 2000 else {"omitted_characters": size, "sha256": digest(observed)}


def candidate_path(root, name):
    path = require_path(root, name)
    if path.parent == root and path.name.lower() in ("goal-ledger.json", "run-context.json"):
        raise ValueError("The run's own ledger/context changes during the run and cannot be frozen")
    return path


def require_path(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute() or "\\" in name:
        raise ValueError("Path must be nonempty relative POSIX path")
    target = root / name
    if root.resolve() not in target.resolve().parents:
        raise ValueError("Path escapes run folder")
    if any(p.is_symlink() for p in [target, *target.parents] if p != root and root in p.parents):
        raise ValueError("Symlink in run path")
    if not target.is_file() or target.stat().st_size > MAX_FILE:
        raise ValueError("Expected existing file <=16MiB: " + name)
    return target


def filehash(root, name):
    return digest_bytes(require_path(root, name).read_bytes())


def ptr(obj, pointer):
    if pointer == "":
        return obj
    if not pointer.startswith("/"):
        raise KeyError("JSON pointer must start with /")
    for bit in pointer.split("/")[1:]:
        bit = bit.replace("~1", "/").replace("~0", "~")
        if isinstance(obj, dict):
            obj = obj[bit]
        elif isinstance(obj, list):
            if not bit.isdigit() or str(int(bit)) != bit:
                raise KeyError("Noncanonical array index")
            obj = obj[int(bit)]
        else:
            raise KeyError("Not navigable")
    return obj


def same_type_eq(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        if a.keys() != b.keys():
            return False
        for key in a:
            if not same_type_eq(a[key], b[key]):
                return False
        return True
    if isinstance(a, list):
        if len(a) != len(b):
            return False
        for left, right in zip(a, b):
            if not same_type_eq(left, right):
                return False
        return True
    return a == b


def validate_config(c):
    if not isinstance(c, dict) or not ID.fullmatch(c.get("run_id", "")):
        raise ValueError("Invalid run_id")
    n = c.get("max_loops")
    if "context_required" in c and type(c["context_required"]) is not bool:
        raise ValueError("context_required must be boolean")
    if type(n) is not int or not 1 <= n <= 10000:
        raise ValueError("max_loops must be integer 1..10000")
    for name in ("task", "goal"):
        if not isinstance(c.get(name), str) or not c[name].strip():
            raise ValueError("Missing " + name)
    cs = c.get("criteria")
    if not isinstance(cs, list) or not 1 <= len(cs) <= 20:
        raise ValueError("Need 1..20 criteria")
    ids = []
    for cr in cs:
        if not isinstance(cr, dict) or not ID.fullmatch(cr.get("id", "")):
            raise ValueError("Invalid criterion id")
        ids.append(cr["id"])
        if not isinstance(cr.get("description"), str) or not cr["description"].strip():
            raise ValueError("criterion missing description")
        if cr.get("oracle") != "JSON_VALUE":
            raise ValueError("Only JSON_VALUE machine oracles are accepted")
        if not isinstance(cr.get("pointer"), str) or not cr["pointer"].startswith("/"):
            raise ValueError("Invalid JSON pointer")
        if cr.get("operator") not in ("EQ", "GTE", "LTE"):
            raise ValueError("Unsupported comparison")
        expected = cr.get("expected")
        if cr["operator"] in ("GTE", "LTE") and not is_number(expected):
            raise ValueError("Threshold must be finite numeric (not boolean)")
        if "expected" not in cr:
            raise ValueError("Missing expected value")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate criterion id")
    if "baseline_artifact" in c and (not isinstance(c["baseline_artifact"], str) or not c["baseline_artifact"]):
        raise ValueError("baseline_artifact must be a nonempty relative path")
    return c


def context_guard(root, operation):
    path = Path(__file__).resolve().parents[2] / "loop-executor/scripts/run_context.py"
    spec = importlib.util.spec_from_file_location("loopmos_context", path)
    context = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(context)
    context.guard(root.resolve() / "goal-ledger.json", operation)


def atomic_write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def parse_067(raw):
    """The looser reading of 0.6.7, only to recognise what an older ledger recorded."""
    def invalid(value):
        raise ValueError("Non-finite JSON number")
    return json.loads(raw, parse_constant=invalid)


def evidence_status(root, cr, index, artifact_sha, baseline_sha=None, parse=parse_json):
    path = f"evidence/loop-{index:04d}/{cr['id']}.json"
    if baseline_sha and artifact_sha == baseline_sha:
        # Byte-identical to the frozen baseline: no change to evaluate, whatever the evidence says.
        return {"criterion_id": cr["id"], "path": path, "sha256": None, "status": "UNKNOWN", "reason": "EMPTY_DIFF"}
    sealed = None
    try:
        raw = require_path(root, path).read_bytes()
        sealed = digest_bytes(raw)
        obj = parse(raw)
        if not isinstance(obj, dict) or obj.get("artifact_sha256") != artifact_sha or obj.get("criterion_id") != cr["id"]:
            return {"criterion_id": cr["id"], "path": path, "sha256": digest_bytes(raw), "status": "UNKNOWN", "reason": "EVIDENCE_NOT_BOUND_TO_ARTIFACT"}
        observed = ptr(obj, cr["pointer"])
        want, op = cr["expected"], cr["operator"]
        if op == "EQ":
            passed = same_type_eq(observed, want)
        else:
            if not is_number(observed):
                return {"criterion_id": cr["id"], "path": path, "sha256": digest_bytes(raw), "status": "UNKNOWN", "reason": "NON_NUMERIC_OBSERVATION"}
            passed = observed >= want if op == "GTE" else observed <= want
        return {"criterion_id": cr["id"], "path": path, "sha256": digest_bytes(raw), "status": "PASS" if passed else "FAIL", "observed": brief(observed)}
    except (OSError, ValueError, KeyError, IndexError, TypeError, RecursionError) as ex:
        # A missing/invalid test is UNKNOWN, never implicit success.
        return {"criterion_id": cr["id"], "path": path, "sha256": sealed, "status": "UNKNOWN", "reason": "EVIDENCE_UNAVAILABLE_OR_INVALID", "detail": type(ex).__name__}


def same_check(now, recorded):
    """Ledgers written before 0.6.8 hold large measurements whole and no hash for unusable evidence."""
    old = dict(recorded)
    if "observed" in old:
        old["observed"] = brief(old["observed"])
    if old.get("reason") == "EVIDENCE_UNAVAILABLE_OR_INVALID" and old.get("sha256") is None and old.get("detail") == now.get("detail"):
        old["sha256"] = now["sha256"]
    return now == old


def verify_state(root, state):
    if not isinstance(state, dict):
        raise ValueError("Ledger must be an object")
    if state.get("schema") != SCHEMA:
        raise ValueError("Schema mismatch")
    config = validate_config(state.get("config"))
    if digest(config) != state.get("config_hash"):
        raise ValueError("Frozen configuration mutated")
    baseline = config.get("baseline_artifact")
    if baseline is None:
        if "baseline_sha256" in state:
            raise ValueError("Baseline hash without baseline_artifact")
    elif state.get("baseline_sha256") != filehash(root, baseline):
        raise ValueError("Baseline modified")
    rows = state.get("receipts", [])
    if len(rows) > config["max_loops"]:
        raise ValueError("Over cap")
    prev_receipt = None
    prev_feedback = None
    for j, rec in enumerate(rows, 1):
        if rec["i"] != j:
            raise ValueError("Nonsequential loop")
        if rec["artifact_sha256"] != filehash(root, rec["artifact"]):
            raise ValueError(f"Artifact modified loop {j}")
        if rec["prev_feedback_sha256"] != prev_feedback:
            raise ValueError("Feedback chain broken")
        if j > 1 and not str(rec.get("feedback_applied", "")).strip():
            raise ValueError("Missing feedback application")
        actual = [evidence_status(root, cr, j, rec["artifact_sha256"], state.get("baseline_sha256")) for cr in config["criteria"]]
        if len(actual) != len(rec["checks"]):
            raise ValueError("Evidence bytes/status changed")
        for cr, new, old in zip(config["criteria"], actual, rec["checks"]):
            if not same_check(new, old) and not same_check(
                    evidence_status(root, cr, j, rec["artifact_sha256"], state.get("baseline_sha256"), parse_067), old):
                raise ValueError(f"Evidence bytes/status changed after loop {j} was recorded: {new['path']}. "
                                 "Restore the recorded file, or move a result that arrived late out of the way")
        if rec["all_pass"] != all(x["status"] == "PASS" for x in rec["checks"]):
            raise ValueError("Pass state inconsistent")
        if prev_receipt != rec["prev_receipt_sha256"]:
            raise ValueError("Receipt chain broken")
        rr = {k:v for k,v in rec.items() if k != "receipt_sha256"}
        if digest(rr) != rec["receipt_sha256"]:
            raise ValueError("Receipt mutated")
        if digest({"text": rec["feedback"]}) != rec["feedback_sha256"]:
            raise ValueError("Feedback mutated")
        prev_receipt = rec["receipt_sha256"]
        prev_feedback = rec["feedback_sha256"]
        if rec["all_pass"] and j != len(rows):
            raise ValueError("Continued after goal passed")
    pending = state.get("pending")
    if pending:
        if len(rows) >= config["max_loops"] or any(r["all_pass"] for r in rows):
            raise ValueError("Pending after terminal")
        if pending["i"] != len(rows) + 1:
            raise ValueError("Pending loop id invalid")
        if filehash(root, pending["artifact"]) != pending["artifact_sha256"]:
            raise ValueError("Pending artifact modified")
        if pending["prev_feedback_sha256"] != prev_feedback:
            raise ValueError("Pending feedback mismatch")
        if pending["i"] > 1 and not pending.get("feedback_applied", "").strip():
            raise ValueError("Missing pending feedback_application")
    block = state.get("block")
    if block is not None:
        if not isinstance(block, dict) or not isinstance(block.get("reason"), str) or not block["reason"].strip():
            raise ValueError("Invalid block reason")
        if digest({"reason": block["reason"]}) != block.get("digest"):
            raise ValueError("Block reason changed")
    expected = ("GOAL_REACHED" if rows and rows[-1]["all_pass"] else
                "BUDGET_EXHAUSTED" if len(rows) == config["max_loops"] else
                "BLOCKED" if block else "ACTIVE")
    if state.get("status") != expected:
        raise ValueError("Wrong terminal status")
    if expected not in ("ACTIVE", "BLOCKED") and pending:
        raise ValueError("Terminal with pending")
    return {"integrity": "VALID", "verification_level": "MECHANICALLY_VALIDATED_LEDGER_ONLY",
            "status": expected, "closed_loops": len(rows), "max_loops": config["max_loops"],
            "goal_reached": expected == "GOAL_REACHED", "pending": bool(pending)}


def get(root):
    root = root.resolve()
    state = json.loads((root / "goal-ledger.json").read_bytes())
    verify_state(root, state)
    return state


def init(root, config_file):
    root.mkdir(parents=True, exist_ok=True)
    if (root / "goal-ledger.json").exists():
        raise ValueError("Run already exists")
    c = validate_config(parse_json(config_file.read_bytes()))
    constraints = c.get("constraints", [])
    if not isinstance(constraints, list) or not all(isinstance(x, str) and x.strip() for x in constraints):
        raise ValueError("constraints must be a list of nonempty strings")
    s = {"schema": SCHEMA, "config": c, "config_hash": digest(c), "status": "ACTIVE", "receipts": [], "pending": None, "block": None}
    if "baseline_artifact" in c:
        candidate_path(root.resolve(), c["baseline_artifact"])
        s["baseline_sha256"] = filehash(root.resolve(), c["baseline_artifact"])
    atomic_write(root / "goal-ledger.json", s)
    return verify_state(root.resolve(), s)


def freeze(root, artifact, feedback_used=None, applied=None, no_change_reason=None):
    s = get(root)
    if s["status"] != "ACTIVE" or s["pending"]:
        raise ValueError("Not available for freeze")
    i = len(s["receipts"]) + 1
    prev = s["receipts"][-1] if i > 1 else None
    if (feedback_used or None) != (prev["feedback_sha256"] if prev else None):
        raise ValueError("Must supply exact previous feedback digest")
    if prev and not (applied and applied.strip()):
        raise ValueError("Must state what previous feedback changed")
    candidate_path(root, artifact)
    sha = filehash(root, artifact)
    if prev and sha == prev["artifact_sha256"] and not (no_change_reason and no_change_reason.strip()):
        raise ValueError("Unchanged candidate requires new check/reason")
    context_guard(root, "freeze")
    s["pending"] = {"i": i, "artifact": artifact, "artifact_sha256": sha,
        "prev_feedback_sha256": feedback_used, "feedback_applied": applied or "",
        "no_change_reason": no_change_reason or ""}
    atomic_write(root / "goal-ledger.json", s)
    return {"status": "FROZEN", "i": i, "artifact_sha256": sha}


def record(root, feedback):
    if not isinstance(feedback, str) or not feedback.strip() or len(feedback) > 4000:
        raise ValueError("Feedback must be nonempty, max 4000 chars")
    s = get(root)
    p = s["pending"]
    if not p or s["status"] != "ACTIVE":
        raise ValueError("No active frozen candidate")
    i = p["i"]
    checks = [evidence_status(root, cr, i, p["artifact_sha256"], s.get("baseline_sha256")) for cr in s["config"]["criteria"]]
    if all(x["status"] == "UNKNOWN" for x in checks) and not any(x.get("reason") == "EMPTY_DIFF" for x in checks):
        raise ValueError("No completed oracle check; loop remains frozen, not closed")
    context_guard(root, "record")
    reached = all(x["status"] == "PASS" for x in checks)
    prev = s["receipts"][-1] if s["receipts"] else None
    rec = {**p, "checks": checks, "all_pass": reached,
        "feedback": feedback, "feedback_sha256": digest({"text": feedback}),
        "prev_receipt_sha256": prev["receipt_sha256"] if prev else None}
    rec["receipt_sha256"] = digest(rec)
    s["receipts"].append(rec)
    s["pending"] = None
    s["status"] = "GOAL_REACHED" if reached else ("BUDGET_EXHAUSTED" if i == s["config"]["max_loops"] else "ACTIVE")
    atomic_write(root / "goal-ledger.json", s)
    return verify_state(root, s)


def block(root, reason):
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 4000:
        raise ValueError("block reason required, <=4000 characters")
    s = get(root)
    if s["status"] != "ACTIVE":
        raise ValueError("Cannot block terminal run")
    s["block"] = {"reason": reason, "digest": digest({"reason": reason})}
    s["status"] = "BLOCKED"
    atomic_write(root / "goal-ledger.json", s)
    return verify_state(root, s)


def main():
    if hasattr(sys.stdout, "reconfigure"):  # a Windows console code page cannot carry every character
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    x = sub.add_parser("init"); x.add_argument("--run-dir", type=Path, required=True); x.add_argument("--config", type=Path, required=True)
    x = sub.add_parser("freeze"); x.add_argument("--run-dir", type=Path, required=True); x.add_argument("--artifact", required=True); x.add_argument("--feedback-used"); x.add_argument("--applied"); x.add_argument("--no-change-reason")
    x = sub.add_parser("record"); x.add_argument("--run-dir", type=Path, required=True); x.add_argument("--feedback", required=True)
    x = sub.add_parser("status"); x.add_argument("--run-dir", type=Path, required=True)
    x = sub.add_parser("block"); x.add_argument("--run-dir", type=Path, required=True); x.add_argument("--reason", required=True)
    args = ap.parse_args()
    try:
        if args.command == "init": result = init(args.run_dir, args.config)
        elif args.command == "freeze": result = freeze(args.run_dir, args.artifact, args.feedback_used, args.applied, args.no_change_reason)
        elif args.command == "record": result = record(args.run_dir, args.feedback)
        elif args.command == "block": result = block(args.run_dir, args.reason)
        else: result = verify_state(args.run_dir.resolve(), get(args.run_dir))
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        print(json.dumps({"error": str(exc), "integrity": "INVALID"}, ensure_ascii=False))
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())

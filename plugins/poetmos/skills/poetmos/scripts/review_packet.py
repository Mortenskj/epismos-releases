"""Prepare one reviewer input. Input is a JSON object on stdin."""
import argparse
import json
import re
import sys

HERMENEUTIC = "poetmos-hermeneutic-checker"
FIRST_TIME = "poetmos-first-time-reader"
GHOST = "poetmos-ghost-reader"
ROLES = (HERMENEUTIC, FIRST_TIME, GHOST)
EVIDENCE_KINDS = {
    "claim-auditor": "source-extract",
    "journey-verifier": "observed-path",
    "voice-keeper": "approved-voice",
    "continuity-editor": "continuity-record",
    "agency-checker": "choice-terms",
    "transfer-designer": "verified-rule",
}
INPUT_KEYS = {"reader_task", "visible", "approved_context"}
DESK_KEYS = {"reader_task", "visible", "evidence"}
MAX_INPUT_BYTES = 256 * 1024


def text(value, field, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError(f"{field} must be nonblank text of at most {limit} characters")
    value.encode("utf-8")
    return value


def collect_excerpts(entries, field, prefix, limit, fields):
    if not isinstance(entries, list) or not 1 <= len(entries) <= limit:
        raise ValueError(f"{field} must contain 1 to {limit} excerpts")
    result = []
    ids = set()
    labels = " and ".join(fields)
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() != {"id", *fields}:
            raise ValueError(f"Each {field} excerpt must contain only id and {labels}")
        identifier = entry["id"]
        if (
            not isinstance(identifier, str)
            or not re.fullmatch(prefix + r"[1-9][0-9]?", identifier)
            or identifier in ids
        ):
            raise ValueError(f"{field} IDs must be unique and look like {prefix}1")
        ids.add(identifier)
        excerpt = {"id": identifier}
        for name, length in fields.items():
            excerpt[name] = text(entry[name], f"{identifier}.{name}", length)
        result.append(excerpt)
    return result


def prepare_packet(role, bundle):
    if role not in ROLES and role not in EVIDENCE_KINDS:
        raise ValueError("Unknown review role")
    kind = EVIDENCE_KINDS.get(role)
    keys = DESK_KEYS if kind else INPUT_KEYS
    if not isinstance(bundle, dict) or bundle.keys() - keys:
        raise ValueError("Unexpected input fields")
    task = text(bundle.get("reader_task"), "reader_task", 600)
    excerpts = collect_excerpts(bundle.get("visible"), "visible", "S", 12, {"text": 8000})

    packet = {
        "role": role,
        "reader_task": task,
        "visible": excerpts[:1] if role == FIRST_TIME else excerpts,
    }
    if role == HERMENEUTIC and "approved_context" in bundle:
        packet["approved_context"] = text(bundle["approved_context"], "approved_context", 8000)
    if kind:
        evidence = bundle.get("evidence")
        if not isinstance(evidence, dict) or evidence.keys() != {"kind", "items"} or evidence["kind"] != kind:
            raise ValueError(f"{role} requires evidence of kind {kind}")
        packet["evidence"] = {
            "kind": kind,
            "items": collect_excerpts(evidence["items"], "evidence", "E", 8, {"locator": 600, "text": 8000}),
        }
    return packet


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=(*ROLES, *EVIDENCE_KINDS))
    args = parser.parse_args()
    raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        parser.error("Input exceeds 256 KiB")
    try:
        packet = prepare_packet(args.role, json.loads(raw, object_pairs_hook=unique_object))
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write((json.dumps(packet, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()

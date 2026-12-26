"""Hash a frozen revision snapshot or preview a scoped text-only patch from JSON stdin."""
import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict

from review_packet import unique_object

MAX_INPUT_BYTES = 1024 * 1024
MAX_BLOCKS = 64
MAX_TEXT = 16_000
MAX_EDITS = 64
MAX_PROTECTED = 64


def fields(value, expected, label):
    if not isinstance(value, dict) or value.keys() != expected:
        raise ValueError(f"{label} has missing or unexpected fields")


def sequence(value, limit, label, minimum=0):
    if not isinstance(value, list) or not minimum <= len(value) <= limit:
        raise ValueError(f"{label} must contain {minimum} to {limit} items")
    return value


def exact_text(value, label, allow_empty=False):
    if not isinstance(value, str) or len(value) > MAX_TEXT or not (allow_empty or value):
        raise ValueError(f"{label} has invalid text length or type")
    value.encode("utf-8")
    return value


def digest(value):
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def unique_span(text, quote, label):
    start = text.find(quote)
    if start < 0 or text.find(quote, start + 1) >= 0:
        raise ValueError(f"{label} must occur exactly once in its block")
    return start, start + len(quote)


def attached(text, start, end):
    """What a passage has grown together with: the 1 in "140 kr." around "40 kr."."""
    before = after = ""
    if text[start].isdigit():
        signs = r"[-\u2212\u2013+$\u20ac\u00a3]"
        window = text[max(0, start - 32):start]
        before = re.search(rf"(?:{signs}|\w[.,:/]?)*$", window).group()
        if not re.search(rf"{signs}|\d", before):
            before = ""
        # A space only groups thousands: "1 500", not "1 40" or "2026 500".
        if not before and re.match(r"\d{3}(?!\d)", text[start:end]):
            grouped = re.search(rf"{signs}?(?<!\w)\d{{1,3}}(?:[ \u00a0\u202f]\d{{3}})*[ \u00a0\u202f]$", window)
            before = grouped.group() if grouped else ""
    elif re.match(r"\w", text[start]):
        before = re.search(r"\w*$", text[max(0, start - 32):start]).group()
    if re.search(r"\d[.,]?$", text[start:end]):
        after = re.match(r"(?:[.,:/]?\d|[ \u00a0\u202f]\d{3}(?!\d))*\w*", text[end:end + 32]).group()
    elif re.match(r"\w", text[end - 1]):
        after = re.match(r"\w*", text[end:end + 32]).group()
    return before, after


def inspect_snapshot(snapshot):
    fields(snapshot, {"blocks", "editable", "protected"}, "Snapshot")
    blocks = {}
    for block in sequence(snapshot["blocks"], MAX_BLOCKS, "blocks", minimum=1):
        fields(block, {"id", "text"}, "Block")
        identifier = block["id"]
        if not isinstance(identifier, str) or not re.fullmatch(r"B[1-9][0-9]?", identifier) or identifier in blocks:
            raise ValueError("Block IDs must be unique and look like B1")
        blocks[identifier] = exact_text(block["text"], "Block", allow_empty=True)

    editable = set()
    for identifier in sequence(snapshot["editable"], MAX_BLOCKS, "editable"):
        if not isinstance(identifier, str) or identifier not in blocks or identifier in editable:
            raise ValueError("Editable IDs must name unique existing blocks")
        editable.add(identifier)

    protected = defaultdict(list)
    for item in sequence(snapshot["protected"], MAX_PROTECTED, "protected"):
        fields(item, {"block", "text"}, "Protected passage")
        identifier = item["block"]
        if not isinstance(identifier, str) or identifier not in blocks:
            raise ValueError("Protected passage must name an existing block")
        quote = exact_text(item["text"], "Protected passage")
        protected[identifier].append(unique_span(blocks[identifier], quote, "Protected passage"))

    return blocks, editable, protected


def preview(request):
    fields(request, {"snapshot", "snapshot_sha256", "edits"}, "Request")
    snapshot = request["snapshot"]
    blocks, editable, protected = inspect_snapshot(snapshot)
    original_hash = digest(snapshot)
    if request["snapshot_sha256"] != original_hash:
        raise ValueError("Snapshot hash mismatch")
    edits = sequence(request["edits"], MAX_EDITS, "edits")
    changes = defaultdict(list)
    for edit in edits:
        fields(edit, {"block", "before", "after"}, "Edit")
        identifier = edit["block"]
        if not isinstance(identifier, str) or identifier not in editable:
            raise ValueError("Edit is outside editable blocks")
        before = exact_text(edit["before"], "Before")
        after = exact_text(edit["after"], "After", allow_empty=True)
        if before == after:
            raise ValueError("Edit does not change text")
        start, end = unique_span(blocks[identifier], before, "Edit anchor")
        if any(start < lock_end and lock_start < end for lock_start, lock_end in protected[identifier]):
            raise ValueError("Edit overlaps protected text")
        changes[identifier].append((start, end, after))

    revised = []
    for identifier, original in blocks.items():
        parts = []
        cursor = 0
        for start, end, after in sorted(changes.get(identifier, [])):
            if start < cursor:
                raise ValueError("Edit ranges overlap")
            parts.extend((original[cursor:start], after))
            cursor = end
        parts.append(original[cursor:])
        text = "".join(parts)
        if len(text) > MAX_TEXT:
            raise ValueError("Revised block exceeds 16000 characters")
        for start, end in protected[identifier]:
            span = unique_span(text, original[start:end], f"Revised protected passage in {identifier}")
            if any(now and now != was for now, was in zip(attached(text, *span), attached(original, start, end))):
                raise ValueError(f"Edit joins text onto protected passage in {identifier}")
        revised.append({"id": identifier, "text": text})

    return {
        "verification": "TEXT_ONLY",
        "snapshot_sha256": original_hash,
        "result_sha256": digest(revised),
        "edit_count": len(edits),
        "blocks": revised,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("snapshot", "apply"))
    args = parser.parse_args()
    raw = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        parser.error("Input exceeds 1 MiB")
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
        if args.operation == "snapshot":
            inspect_snapshot(data)
            result = {"snapshot_sha256": digest(data)}
        else:
            result = preview(data)
    except (ValueError, RecursionError) as error:
        parser.error(str(error))
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


if __name__ == "__main__":
    main()

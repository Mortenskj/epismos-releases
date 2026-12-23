#!/usr/bin/env python3
"""harnessMOS 0.1.0: read-only, bounded snapshot checks. Never execute target code.

Python >=3.10; optional installed parsers PyYAML and markdown-it-py.
No installation, network requests, extraction, or writes in the checker.
Output is JSON on stdout. Redirect OUTSIDE the input tree.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import platform
import re
import stat
import sys
import unicodedata
import zipfile
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

VERSION = "0.1.0"
PROFILE = "HARNESS_SNAPSHOT_SUBSET_2026_10_02"
MAX_ENTRIES = 1000
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024
MAX_ARCHIVE = 40 * 1024 * 1024
MAX_DEPTH = 48
try:
    import yaml
except ImportError:
    yaml = None
try:
    from markdown_it import MarkdownIt
except ImportError:
    MarkdownIt = None


class BoundaryError(Exception):
    """Snapshot cannot be safely or unambiguously established."""


@dataclass
class Snapshot:
    files: dict[str, bytes] = field(default_factory=dict)
    directories: set[str] = field(default_factory=lambda: {""})
    unavailable: set[str] = field(default_factory=set)
    observations: list[dict] = field(default_factory=list)
    source_complete: bool = True
    excerpt_mode: bool = False
    root_skill_directory: str = ""
    mode: str = ""
    entries: int = 0
    total: int = 0
    identities: dict[str, str] = field(default_factory=dict)

    def issue(self, rule: str, kind: str, path: str, message: str, *, line=None, **extra):
        self.observations.append(dict(rule=rule, kind=kind, path=path, line=line,
                                      location_precision="block_start" if line else "file",
                                      message=message, **extra))

    def register(self, name: str) -> str:
        if not name or "\\" in name or "\x00" in name or any(ord(c) < 32 for c in name):
            raise BoundaryError("Unsupported or unsafe archive/path spelling")
        p = PurePosixPath(name)
        if p.is_absolute() or any(c in ("", ".", "..") for c in name.split("/")) or ":" in name:
            raise BoundaryError("Absolute, traversing, ambiguous or drive/stream path rejected")
        if len(p.parts) > MAX_DEPTH:
            raise BoundaryError("Snapshot depth exceeds local budget")
        key = unicodedata.normalize("NFC", name).casefold()
        if key in self.identities:
            raise BoundaryError("Duplicate or case/Unicode-colliding snapshot paths")
        self.identities[key] = name
        self.entries += 1
        if self.entries > MAX_ENTRIES:
            raise BoundaryError("Snapshot entry budget exceeded")
        for parent in p.parents:
            self.directories.add("" if str(parent) == "." else str(parent))
        return name

    def add(self, name: str, data: bytes):
        self.total += len(data)
        if len(data) > MAX_FILE or self.total > MAX_TOTAL:
            raise BoundaryError("Snapshot byte budget exceeded")
        self.files[name] = data


def snapshot(target: Path, *, partial: bool = False) -> Snapshot:
    s = Snapshot(source_complete=not partial, excerpt_mode=partial)
    if target.is_symlink():
        raise BoundaryError("Input itself is a symlink; select a stable ordinary input")
    if target.is_dir():
        s.mode = "directory"
        root = target.resolve()
        s.root_skill_directory = root.name

        def visit(base: Path, depth: int):
            if depth > MAX_DEPTH:
                raise BoundaryError("Directory depth exceeds local budget")
            try:
                entries = sorted(base.iterdir(), key=lambda x: x.name)
            except OSError as e:
                name = base.relative_to(root).as_posix()
                name = "" if name == "." else name
                s.unavailable.add(name)
                s.issue("read-directory", "ERROR", name, type(e).__name__ + ": directory could not be read")
                return
            for p in entries:
                name = s.register(p.relative_to(root).as_posix())
                try:
                    mode = p.lstat().st_mode
                    if stat.S_ISLNK(mode) or not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
                        s.unavailable.add(name)
                        s.issue("snapshot-special-file", "REVIEW", name, "Not followed/read: symlink or special file")
                    elif stat.S_ISDIR(mode):
                        s.directories.add(name)
                        visit(p, depth + 1)
                    elif p.stat().st_size > MAX_FILE:
                        s.unavailable.add(name)
                        s.issue("file-budget", "REVIEW", name, "File exceeds the 2 MiB local reading budget")
                    else:
                        with p.open("rb") as handle:
                            data = handle.read(MAX_FILE + 1)
                        s.add(name, data)
                except OSError as e:
                    s.unavailable.add(name)
                    s.issue("read-file", "ERROR", name, type(e).__name__ + ": file could not be read")
        visit(root, 0)
    elif target.is_file() and target.suffix.lower() == ".zip":
        s.mode = "zip-in-memory"
        if target.stat().st_size > MAX_ARCHIVE:
            raise BoundaryError("Compressed archive exceeds local budget")
        try:
            with zipfile.ZipFile(target) as archive:
                entries = archive.infolist()
                if len(entries) > MAX_ENTRIES or sum(x.file_size for x in entries) > MAX_TOTAL:
                    raise BoundaryError("Archive entry or declared byte budget exceeded")
                planned = []
                for entry in entries:
                    name = s.register(entry.filename.rstrip("/") if entry.is_dir() else entry.filename)
                    mode = entry.external_attr >> 16
                    if stat.S_ISLNK(mode) or (stat.S_IFMT(mode) and not (stat.S_ISREG(mode) or stat.S_ISDIR(mode))):
                        raise BoundaryError("Archive contains a symlink or special file")
                    if entry.flag_bits & 1:
                        raise BoundaryError("Encrypted archive is outside this profile")
                    if entry.file_size > MAX_FILE:
                        raise BoundaryError("Archive member exceeds the 2 MiB local budget")
                    if entry.is_dir():
                        s.directories.add(name)
                    else:
                        planned.append((entry, name))
                if any(n in s.directories for _, n in planned):
                    raise BoundaryError("File/directory identity collision")
                for entry, name in planned:
                    try:
                        with archive.open(entry) as f:
                            data = f.read(MAX_FILE + 1)
                        s.add(name, data)
                    except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as e:
                        s.unavailable.add(name)
                        s.issue("read-archive-member", "ERROR", name, type(e).__name__ + ": member unavailable or CRC failed")
        except zipfile.BadZipFile as e:
            raise BoundaryError("Invalid ZIP container") from e
    elif target.is_file():
        s.mode = "single-file"
        s.source_complete = False
        name = s.register(target.name)
        with target.open("rb") as f:
            s.add(name, f.read(MAX_FILE + 1))
    else:
        raise BoundaryError("Input missing or not an ordinary file/directory")
    return s


def yaml_mapping(text: str):
    """Strict safe YAML: duplicate keys rejected; aliases outside pilot profile."""
    if yaml is None:
        raise ImportError("PyYAML unavailable")
    if any(isinstance(t, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken)) for t in yaml.scan(text)):
        raise NotImplementedError("YAML anchors/aliases need separate review in this pilot")

    class Unique(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        out = {}
        for key_node, val_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str):
                raise ValueError("Mapping keys must be strings")
            if key in out:
                raise ValueError("Duplicate YAML key: " + key)
            out[key] = loader.construct_object(val_node, deep=deep)
        return out
    Unique.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    data = yaml.load(text, Loader=Unique)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML mapping")
    return data


def strip_frontmatter(text: str):
    lines = text.lstrip("\ufeff").splitlines(keepends=True)
    if not lines or lines[0].strip("\r\n") != "---":
        return None, text, 0
    for i in range(1, len(lines)):
        if lines[i].strip("\r\n") == "---":
            return "".join(lines[1:i]), "\n" * (i + 1) + "".join(lines[i + 1:]), i + 1
    return None, text, -1


def check_skill(s: Snapshot, path: str, text: str, names: dict[str, list[str]]):
    header, body, stop = strip_frontmatter(text)
    if header is None:
        s.issue("skill-frontmatter", "REVIEW" if s.excerpt_mode else "FINDING", path,
                "Header boundary not established in excerpt" if s.excerpt_mode else "Missing opening or closing YAML frontmatter delimiter", line=1)
        return
    try:
        data = yaml_mapping(header)
    except (ImportError, NotImplementedError, RecursionError) as e:
        s.issue("skill-frontmatter", "REVIEW", path, str(e), line=1)
        return
    except Exception as e:
        if isinstance(e, (ValueError,)) or (yaml is not None and isinstance(e, yaml.YAMLError)):
            s.issue("skill-frontmatter", "FINDING", path, "Invalid or ambiguous YAML: " + str(e)[:180], line=1)
            return
        raise
    name = data.get("name")
    if not isinstance(name, str) or not (1 <= len(name) <= 64) or name != name.lower() or not all(c.isalnum() or c == "-" for c in name) or name.startswith("-") or name.endswith("-") or "--" in name:
        s.issue("skill-name", "FINDING", path, "name must be 1–64 lowercase Unicode alphanumeric/hyphen characters, without edge/consecutive hyphens", line=1)
    if isinstance(name, str):
        names.setdefault(name, []).append(path)
        parent = PurePosixPath(path).parent.name or s.root_skill_directory
        if parent and name != parent:
            s.issue("skill-directory-name", "FINDING", path, "name does not exactly match the containing directory", line=1)
        elif not parent:
            s.issue("skill-directory-name", "REVIEW", path, "Containing directory identity is not provided by this snapshot", line=1)
    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
        s.issue("skill-description", "FINDING", path, "description must be a nonblank string of at most 1024 characters", line=1)
    for key in ("license", "allowed-tools"):
        if key in data and not isinstance(data[key], str):
            s.issue("skill-optional-fields", "FINDING", path, key + " must be a string", line=1)
    if "compatibility" in data:
        value = data["compatibility"]
        if not isinstance(value, str) or not value.strip() or len(value) > 500:
            s.issue("skill-optional-fields", "FINDING", path, "compatibility must be a nonblank string of at most 500 characters", line=1)
    if "metadata" in data:
        value = data["metadata"]
        if not isinstance(value, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in value.items()):
            s.issue("skill-optional-fields", "FINDING", path, "metadata must map strings to strings", line=1)
    if not body.strip():
        s.issue("skill-empty-body", "FINDING", path, "No task instructions after frontmatter (harnessMOS local rule)", line=stop + 1)


def resolve_reference(source: str, destination: str):
    try:
        url = urlsplit(destination)
        if url.scheme or url.netloc:
            return None, "external"
        value = unquote(url.path, errors="strict")
    except (ValueError, UnicodeError):
        return None, "invalid"
    if not value:
        return None, "anchor"
    if "\x00" in value:
        return None, "invalid"
    if value.startswith(("/", "\\")) or "\\" in value:
        return None, "outside"
    parts = list(PurePosixPath(source).parent.parts)
    for item in value.split("/"):
        if item in ("", "."):
            continue
        if item == "..":
            if not parts:
                return None, "outside"
            parts.pop()
        else:
            parts.append(item)
    return "/".join(parts), "local"


def check_ref(s: Snapshot, source: str, destination: str, line: int, counts: dict):
    target, typ = resolve_reference(source, destination)
    counts[typ] = counts.get(typ, 0) + 1
    if typ in ("external", "anchor"):
        return
    if typ == "outside":
        s.issue("reference-scope", "REVIEW", source, "Target lies outside the supplied snapshot or uses an unsupported path spelling", line=line, target=destination)
        return
    if typ == "invalid":
        s.issue("reference-invalid", "FINDING", source, "Invalid encoded/path target", line=line, target=destination)
        return
    if target in s.files or target in s.directories:
        return
    if not s.source_complete or any(p == "" or target == p or target.startswith(p + "/") for p in s.unavailable):
        s.issue("reference-unverified", "REVIEW", source, "Target unavailable; absence cannot be established", line=line, target=target)
    elif any(n.casefold() == target.casefold() for n in s.files | dict.fromkeys(s.directories)):
        s.issue("reference-case", "REVIEW", source, "Target differs only by case; review portability, not universal missing-file claim", line=line, target=target)
    else:
        s.issue("reference-missing", "FINDING", source, "Active local reference not found in the complete supplied snapshot", line=line, target=target)


def strict_json(text: str):
    def pairs(items):
        data = {}
        for k, v in items:
            if k in data:
                raise ValueError("Duplicate JSON key: " + k)
            data[k] = v
        return data
    return json.loads(text, object_pairs_hook=pairs)


def check_manifest(s: Snapshot, path: str, text: str, counts: dict):
    try:
        data = strict_json(text)
        if not isinstance(data, dict):
            raise ValueError("Expected object")
    except (ValueError, RecursionError) as e:
        s.issue("plugin-json", "FINDING", path, "Invalid/ambiguous JSON: " + str(e)[:160])
        return
    for key in ("name", "version", "description"):
        if not isinstance(data.get(key), str) or not data[key].strip():
            s.issue("plugin-identity-subset", "FINDING", path, key + " must be nonblank for this versioned pilot profile")
    extension = data.get("extensions", {})
    if not isinstance(extension, dict):
        s.issue("plugin-extension-subset", "FINDING", path, "extensions is not an object")
        return
    openai = extension.get("com.openai", {})
    if not isinstance(openai, dict):
        s.issue("plugin-extension-subset", "FINDING", path, "extensions.com.openai is not an object")
        return
    interface = openai.get("interface", {})
    if not isinstance(interface, dict):
        s.issue("plugin-extension-subset", "FINDING", path, "interface is not an object")
        return
    for key in ("logo", "composerIcon"):
        if key in interface:
            if isinstance(interface[key], str) and interface[key]:
                check_ref(s, path, interface[key], 1, counts)
            else:
                s.issue("plugin-asset-subset", "FINDING", path, key + " must be a nonempty path")
    for feature in ("mcp.json", ".mcp.json", ".app.json", "hooks/hooks.json"):
        candidate = str(PurePosixPath(path).parent / feature)
        if candidate in s.files:
            s.issue("plugin-integration-scope", "REVIEW", path, "Integration present; this skills-only subset does not validate its contract", target=candidate)


def analyze(s: Snapshot, expected: list[str] | None = None, required: list[str] | None = None):
    names: dict[str, list[str]] = {}
    md_count = 0
    checked = 0
    refs: dict[str, int] = {}
    manifest_count = 0
    for path, raw in sorted(s.files.items()):
        is_md = PurePosixPath(path).suffix.lower() in (".md", ".markdown")
        is_manifest = PurePosixPath(path).name == "plugin.json"
        if not is_md and not is_manifest:
            continue
        if is_md:
            md_count += 1
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeError:
            s.issue("decode-utf8", "ERROR", path, "Cannot read as UTF-8; not a missing file")
            continue
        checked += 1
        if is_manifest:
            manifest_count += 1
            check_manifest(s, path, text, refs)
        if not is_md:
            continue
        if PurePosixPath(path).name == "SKILL.md":
            check_skill(s, path, text, names)
        if MarkdownIt is None:
            s.issue("markdown-parser", "REVIEW", path, "markdown-it-py unavailable: active-link checks NOT_RUN")
            continue
        _, body, _ = strip_frontmatter(text)
        markdown = MarkdownIt("commonmark")
        # This is a dependency checker, not an HTML renderer. Retain the parsed
        # destination verbatim: mdurl normalization strips e.g. a leading NBSP,
        # silently turning a local filename into an external URL.
        markdown.normalizeLink = lambda destination: destination
        for token in markdown.parse(body):
            line = (token.map[0] + 1) if token.map else 1
            if token.type == "html_block":
                s.issue("html-scope", "REVIEW", path, "Raw HTML references require separate inspection", line=line)
            for child in token.children or []:
                if child.type in ("link_open", "image"):
                    check_ref(s, path, child.attrGet("href" if child.type == "link_open" else "src") or "", line, refs)
                elif child.type == "html_inline":
                    s.issue("html-scope", "REVIEW", path, "Raw HTML references require separate inspection", line=line)
    for name, paths in names.items():
        if len(paths) > 1:
            s.issue("skill-name-collision", "REVIEW", paths[0], "Multiple skills share a name; host discovery ambiguity requires review", related=paths[1:])
    if expected is not None:
        actual = set(names)
        for name in sorted(set(expected) - actual):
            uncertain = not s.source_complete or bool(s.unavailable) or any(x["rule"] in ("decode-utf8", "skill-frontmatter") for x in s.observations)
            s.issue("expected-skill", "REVIEW" if uncertain else "FINDING", "", "Expected skill was not established in snapshot", target=name)
        for name in sorted(actual - set(expected)):
            s.issue("unexpected-skill", "FINDING", names[name][0], "Outside the explicitly expected skill set", target=name)
    for path in required or []:
        if path in s.directories:
            s.issue("required-file", "FINDING", path, "Explicitly required file is a directory in the snapshot")
        elif path not in s.files:
            uncertain = not s.source_complete or any(p == "" or path == p or path.startswith(p + "/") for p in s.unavailable)
            s.issue("required-file", "REVIEW" if uncertain else "FINDING", path, "Explicitly required file not available in snapshot")
    issues = sorted(s.observations, key=lambda x: (x["path"], x["line"] or 0, x["rule"], x.get("target", "")))
    partial = not s.source_complete or bool(s.unavailable) or any(x["kind"] in ("ERROR", "REVIEW") for x in issues)
    findings = sum(x["kind"] == "FINDING" for x in issues)
    decision = "INCOMPLETE" if partial else "FINDINGS" if findings else "EMPTY" if not (md_count or manifest_count) else "PASS_SCOPED"
    inventory = [{"path": p, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for p, b in sorted(s.files.items())]
    digest = hashlib.sha256(json.dumps({"files": inventory, "directories": sorted(s.directories), "unavailable": sorted(s.unavailable), "source_complete": s.source_complete, "excerpt_mode": s.excerpt_mode, "root_skill_directory": s.root_skill_directory}, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return dict(schema_version=1, tool="harnessMOS", version=VERSION, profile=PROFILE,
                execution="PARTIAL" if partial else "COMPLETED", decision=decision,
                finding_count=findings, issues=issues,
                coverage=dict(source_complete=s.source_complete, excerpt_mode=s.excerpt_mode, root_skill_directory=s.root_skill_directory, input_mode=s.mode, entries=s.entries,
                              files_read=len(s.files), documents_selected=md_count + manifest_count,
                              documents_read=checked, skills_with_parsed_names=len(names), unavailable=sorted(s.unavailable), references=refs),
                evidence=dict(snapshot_sha256=digest, files=inventory),
                limits=["PASS_SCOPED covers only the named snapshot checks, not general correctness.",
                        "No external URL fetching, fragment validation, HTML validation, prose/code dependency resolution or runtime execution.",
                        "No target scripts are imported/executed. No host activation, semantic quality or security certification.",
                        "Rule locations identify the containing Markdown block, not necessarily the exact link character.",
                        "Static supplied snapshot; no protection against a concurrently hostile filesystem writer.",
                        "YAML aliases/anchors and integrations require review; plugin JSON checks are not a full platform schema."])


def run(target: str | Path, *, partial: bool = False, expected=None, required=None):
    try:
        return analyze(snapshot(Path(target), partial=partial), expected, required)
    except (BoundaryError, OSError, ValueError, RecursionError) as e:
        return dict(schema_version=1, tool="harnessMOS", version=VERSION, profile=PROFILE,
                    execution="BLOCKED", decision="BLOCKED", finding_count=0,
                    issues=[dict(rule="snapshot-boundary", kind="ERROR", path="", line=None,
                                 message=str(e)[:200])], coverage=None, evidence=None)


def exit_code(report: dict) -> int:
    return {"PASS_SCOPED": 0, "FINDINGS": 1, "INCOMPLETE": 2, "EMPTY": 3, "BLOCKED": 2}[report["decision"]]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="An uploaded ZIP, directory, or single file; read only")
    parser.add_argument("--partial", action="store_true", help="Input is an incomplete excerpt; never infer missing files")
    parser.add_argument("--expect", action="append", default=None, help="Explicit expected skill name; repeat for a bundle")
    parser.add_argument("--required", action="append", default=None, help="Explicit required snapshot-relative file; repeat")
    args = parser.parse_args()
    result = run(args.target, partial=args.partial, expected=args.expect, required=args.required)
    result["runtime"] = {"python": platform.python_version()}
    for dep in ("PyYAML", "markdown-it-py"):
        try:
            result["runtime"][dep] = importlib.metadata.version(dep)
        except importlib.metadata.PackageNotFoundError:
            result["runtime"][dep] = "NOT_AVAILABLE"
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())

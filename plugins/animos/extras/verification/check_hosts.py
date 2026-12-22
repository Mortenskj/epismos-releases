"""Run native installation and skill discovery in disposable host profiles."""
import argparse
from base64 import b64decode
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading

PLUGIN = "animos"
MARKETPLACE = "animos-local"
SELECTOR = f"{PLUGIN}@{MARKETPLACE}"
NAMESPACE = f"{PLUGIN}:{PLUGIN}"
ENTRY = Path("skills") / PLUGIN / "SKILL.md"
READ_PROBES = [ENTRY, ENTRY.parent / "references/acceptance.md", ENTRY.parent / "references/resource-atlas.md",
               ENTRY.parent / "references/video.md"]


def call(args, *, cwd, env, data=None):
    try:
        proc = subprocess.run(
            args, cwd=cwd, env=env, input=data, capture_output=True,
            text=True, encoding="utf-8", timeout=60
        )
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"Timed out: {Path(args[0]).name} {' '.join(args[1:3])}") from exc
    if proc.returncode != 0:
        raise ValueError((proc.stderr or proc.stdout).strip()[:1200])
    return proc.stdout


def installed_matches(source, cache):
    """Check bytes of every supplied file; allow host-generated cache metadata."""
    for path in source.rglob("*"):
        if path.is_file():
            equivalent = cache / path.relative_to(source)
            if not equivalent.is_file() or path.read_bytes() != equivalent.read_bytes():
                raise ValueError(f"File missing or changed in installed copy: {path.relative_to(source)}")
    return hashlib.sha256((cache / ENTRY).read_bytes()).hexdigest()


def codex_check(binary, root, source, temp):
    profile = temp / "codex-profile"
    profile.mkdir()
    kw = {"cwd": temp, "env": dict(os.environ, CODEX_HOME=str(profile))}
    call([binary, "plugin", "marketplace", "add", str(root)], **kw)
    install = json.loads(call([binary, "plugin", "add", SELECTOR, "--json"], **kw))
    listing = json.loads(call([binary, "plugin", "list", "--marketplace", MARKETPLACE, "--json"], **kw))
    installed = next(row for row in listing["installed"] if row["pluginId"] == SELECTOR)
    if not (installed["installed"] and installed["enabled"]):
        raise ValueError("Codex reports the plugin is disabled or not installed")
    cache = Path(install["installedPath"])
    sha = installed_matches(source, cache)
    # The actual Codex discovery API is distinct from a file inventory.
    # Send all messages as one input stream with stdin open until the reply.
    proc = subprocess.Popen(
        [binary, "app-server", "--listen", "stdio://"], text=True, encoding="utf-8",
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kw
    )
    timer = threading.Timer(30, proc.kill)
    timer.start()
    try:
        def exchange(request):
            proc.stdin.write(json.dumps(request) + "\n")
            proc.stdin.flush()
            if "id" not in request:
                return None
            for line in proc.stdout:
                message = json.loads(line)
                if message.get("id") == request["id"]:
                    if "error" in message:
                        raise ValueError(f"Codex discovery error: {message['error'].get('message')}")
                    return message["result"]
            raise ValueError("Codex discovery ended without returning the requested response")
        exchange({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "animos-test", "version": "1"}}})
        exchange({"method": "initialized", "params": {}})
        listing = exchange({"id": 2, "method": "skills/list", "params": {"cwds": [str(temp)], "forceReload": True}})
        matches = [skill for row in listing["data"] for skill in row["skills"]
                   if skill["name"] == NAMESPACE and skill["enabled"]
                   and Path(skill["path"]).resolve() == (cache / ENTRY).resolve()]
        if len(matches) != 1:
            raise ValueError(f"Codex skill discovery returned {len(matches)} matching enabled entries")
        for idx, rel in enumerate(READ_PROBES, start=3):
            read_result = exchange({"id": idx, "method": "fs/readFile", "params": {"path": str(cache / rel)}})
            if b64decode(read_result["dataBase64"]) != (source / rel).read_bytes():
                raise ValueError(f"Codex native file read differed for {rel}")
    finally:
        timer.cancel()
        proc.kill()
        proc.communicate(timeout=5)
    return {"version": call([binary, "--version"], **kw).strip(), "enabled": True,
            "skill_discovered": NAMESPACE, "installed_files_match": True, "native_files_read": [p.name for p in READ_PROBES], "skill_sha256": sha}


def claude_check(binary, root, source, temp):
    profile = temp / "claude-profile"
    profile.mkdir()
    kw = {"cwd": temp, "env": dict(os.environ, CLAUDE_CONFIG_DIR=str(profile))}
    for manifest in [source, root / ".claude-plugin/marketplace.json"]:
        result = json.loads(call([binary, "plugin", "validate", "--strict", "--json", str(manifest)], **kw))
        if not result.get("success"):
            raise ValueError("Claude plugin validation did not pass")
    call([binary, "plugin", "marketplace", "add", str(root)], **kw)
    call([binary, "plugin", "install", SELECTOR], **kw)
    listing = json.loads(call([binary, "plugin", "list", "--json"], **kw))
    installed = next(row for row in listing if row["id"] == SELECTOR)
    if not installed["enabled"]:
        raise ValueError("Claude Code reports the plugin is disabled")
    sha = installed_matches(source, Path(installed["installPath"]))
    inventory = call([binary, "plugin", "details", SELECTOR], **kw)
    if not any("Skills (1)" in line and PLUGIN in line for line in inventory.splitlines()):
        raise ValueError("Claude inventory did not report the expected skill")
    # Native Claude Code tools can also be exercised without calling a model.
    cache = Path(installed["installPath"])
    requests = [
        {"id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {},
         "clientInfo": {"name": "animos-test", "version": "1"}}},
        {"method": "notifications/initialized"},
        {"id": 2, "method": "tools/call", "params": {"name": "Skill", "arguments": {"skill": NAMESPACE}}},
    ]
    for idx, rel in enumerate(READ_PROBES, start=3):
        requests.append({"id": idx, "method": "tools/call",
                         "params": {"name": "Read", "arguments": {"file_path": str(cache / rel)}}})
    proc = subprocess.Popen([binary, "mcp", "serve"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, encoding="utf-8", **kw)
    timer = threading.Timer(30, proc.kill)
    timer.start()
    try:
        for request in requests:
            proc.stdin.write(json.dumps({"jsonrpc": "2.0", **request}) + "\n")
            proc.stdin.flush()
            if "id" not in request:
                continue
            for line in proc.stdout:
                result = json.loads(line)
                if result.get("id") == request["id"]:
                    break
            else:
                raise ValueError("Claude Code closed the native tools connection")
            if "error" in result or result.get("result", {}).get("isError"):
                raise ValueError(f"Claude native tool call failed: {request['method']}")
            if request["id"] == 1:
                continue
            response = json.loads(result["result"]["content"][0]["text"])
            if request["id"] == 2:
                if not response["success"] or response["commandName"] != NAMESPACE:
                    raise ValueError("Claude Skill invocation was unsuccessful")
                continue
            rel = READ_PROBES[request["id"] - 3]
            if response["file"]["content"].rstrip("\n") != (source / rel).read_text(encoding="utf-8").rstrip("\n"):
                raise ValueError(f"Claude native file read differed for {rel}")
    finally:
        timer.cancel()
        proc.kill()
        proc.communicate(timeout=5)
    return {"version": call([binary, "--version"], **kw).strip(), "enabled": True,
            "skill_tool_invoked": True, "native_files_read": [p.name for p in READ_PROBES],
            "skill_discovered": PLUGIN, "installed_files_match": True, "skill_sha256": sha}


def prepare_marketplace(root):
    """Build a local dual-host installer from the adjacent aniMOS plugin."""
    plugin_dir = Path(__file__).resolve().parents[2]
    root.mkdir(parents=True, exist_ok=False)
    try:
        shutil.copytree(plugin_dir, root / "plugins" / PLUGIN,
                        ignore=shutil.ignore_patterns("node_modules", "__pycache__", ".git", "out"))
        owner = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))["author"]
        manifests = {
            ".agents/plugins/marketplace.json": {
                "name": MARKETPLACE, "interface": {"displayName": "aniMOS"},
                "plugins": [{"name": PLUGIN, "source": {"source": "local", "path": "./plugins/animos"},
                             "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                             "category": "Developer Tools"}],
            },
            ".claude-plugin/marketplace.json": {
                "name": MARKETPLACE, "owner": owner,
                "metadata": {"description": "Three.js scenes and video production with aniMOS."},
                "plugins": [{"name": PLUGIN, "source": "./plugins/animos"}],
            },
        }
        for relative, manifest in manifests.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except BaseException:
        shutil.rmtree(root)
        raise


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--host", choices=["codex", "claude", "both"], default="both")
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--root", type=Path, help="Verify an existing aniMOS marketplace")
    group.add_argument("--prepare-marketplace", type=Path, metavar="NEW_DIRECTORY",
                       help="Create a local marketplace for installation, then exit")
    args = cli.parse_args()
    if args.prepare_marketplace:
        destination = args.prepare_marketplace.resolve()
        plugin_dir = Path(__file__).resolve().parents[2]
        if destination == plugin_dir or plugin_dir in destination.parents:
            cli.error("Choose a new directory outside the source plugin")
        if destination.exists():
            cli.error("The marketplace directory already exists")
        prepare_marketplace(destination)
        print(destination)
        return 0
    results = {}
    hosts = ["codex", "claude"] if args.host == "both" else [args.host]
    with tempfile.TemporaryDirectory(prefix="animos-check-") as work:
        root = args.root.resolve() if args.root else Path(work) / "marketplace"
        if not args.root:
            prepare_marketplace(root)
        source = root / "plugins" / PLUGIN
        if not (source / ENTRY).is_file():
            cli.error("Point --root at an aniMOS marketplace")
        for host in hosts:
            binary = shutil.which(host)
            if not binary:
                results[host] = {"status": "UNTESTED", "reason": f"{host} executable missing"}
                continue
            try:
                test = codex_check if host == "codex" else claude_check
                results[host] = {"status": "PASS", **test(binary, root, source, Path(work))}
            except (StopIteration, ValueError, OSError, subprocess.SubprocessError, KeyError) as exc:
                results[host] = {"status": "FAIL", "reason": str(exc)}
    print(json.dumps(results, indent=2))
    return 0 if all(result["status"] == "PASS" for result in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())

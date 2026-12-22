#!/usr/bin/env python3
"""Check the plugin packages in plugins/<id>/ and publish every version that has no release yet.

The version in plugins/<id>/plugin.json decides. For each new one this builds a reproducible
<id>-<version>.zip from the committed files, creates the release <id>-v<version> with the ZIP and
its .sha256 file, reads the digest back from GitHub, and only then marks the plugin `stable` in
docs/catalog.json, which the field guide reads. A failed check stops the run before anything is
published. instructMOS keeps its own release route (see README.md).

usage: release-plugins.py check [--out DIR]     check everything and build the new ZIPs
       release-plugins.py publish [--out DIR]   the same, then publish (needs GH_TOKEN and GH_REPO)
"""
import argparse, base64, hashlib, json, os, re, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = "docs/catalog.json"
OWN_ROUTE = {"instructmos"}
CLIENTS = "Claude Code, Codex"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
# Text that must never leave the private source: local paths, account-bound ids, secrets, other licences.
PRIVATE = re.compile(
    rb"[A-Za-z]:\\+Users\\+[A-Za-z]|/Users/[a-z]|@gmail\.com|chatgpt\.com/library|\blibfile_|\bpluginrel_|"
    rb"\bsk-(?:proj-|ant-)?[A-Za-z0-9_-]{24}|\bghp_[A-Za-z0-9]{30}|\bgithub_pat_|\bAIza[0-9A-Za-z_-]{30}|"
    rb"BEGIN [A-Z ]*PRIVATE KEY|UNLICENSED|[Pp]roprietary \xe2\x80\x94")


def run(*args, **kw):
    return subprocess.run(args, capture_output=True, check=True, cwd=REPO, **kw).stdout


def gh(*args, **kw):
    return run("gh", *args, **kw).decode("utf-8")


def committed_files(pid):
    names, blobs = [], []
    for row in filter(None, run("git", "ls-tree", "-r", "-z", "HEAD", "--", f"plugins/{pid}/").decode("utf-8").split("\0")):
        meta, path = row.split("\t", 1)
        mode, kind, blob = meta.split()
        if kind != "blob" or mode not in ("100644", "100755"):
            raise SystemExit(f"{path}: only regular files can be released ({mode} {kind})")
        names.append(path.removeprefix(f"plugins/{pid}/"))
        blobs.append(blob)
    # `cat-file --batch` answers each id with "<id> blob <size>\n<bytes>\n", in order.
    raw, files, at = run("git", "cat-file", "--batch", input="\n".join(blobs).encode() + b"\n"), {}, 0
    for name in names:
        end = raw.index(b"\n", at)
        size = int(raw[at:end].split()[2])
        files[name], at = raw[end + 1:end + 1 + size], end + 2 + size
    return files


def check(pid, files):
    problems = []
    for need in ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "LICENSE", "README.md"):
        if need not in files:
            problems.append(f"{need} is missing")
    if problems:
        return None, problems
    version = json.loads(files["plugin.json"])["version"]
    if not SEMVER.match(version):
        problems.append(f"version {version!r} is not X.Y.Z")
    for name in ("plugin.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json", "gemini-extension.json"):
        if name in files:
            m = json.loads(files[name])
            if (m.get("name"), m.get("version")) != (pid, version):
                problems.append(f"{name} says {m.get('name')} {m.get('version')}, expected {pid} {version}")
    first = files["README.md"].decode("utf-8").splitlines()[0]
    if not first.lower().startswith(f"# {pid} ") or not first.endswith(f" {version}"):
        problems.append(f"README.md starts with {first!r}")
    if not files["LICENSE"].startswith(b"MIT License"):
        problems.append("LICENSE is not the MIT License")
    for name, data in files.items():
        hit = PRIVATE.search(data)
        if hit:
            problems.append(f"{name} holds private or unlicensed text: {hit.group()[:40]!r}")
        if "__pycache__" in name or name.endswith(".pyc"):
            problems.append(f"{name} is a cache file")
    tag = f"{pid}-v{version}"
    if run("git", "tag", "--list", tag).strip():
        same = subprocess.run(["git", "diff", "--quiet", tag, "HEAD", "--", f"plugins/{pid}"], cwd=REPO).returncode == 0
        if not same:
            problems.append(f"content differs from the published {tag}; raise the version")
    return version, problems


def build(pid, version, files, out):
    # The commit that last touched the plugin gives the timestamp, so the same commit gives the same bytes.
    stamp = time.gmtime(int(run("git", "log", "-1", "--format=%ct", "HEAD", "--", f"plugins/{pid}")))[:6]
    archive = out / f"{pid}-{version}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{pid}/{name}", date_time=stamp)
            info.compress_type, info.external_attr, info.create_system = zipfile.ZIP_DEFLATED, 0o100644 << 16, 3
            z.writestr(info, files[name])
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / f"{archive.name}.sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    return archive, digest


def notes(pid, archive, digest, files):
    lead = files["README.md"].decode("utf-8").splitlines()[2]
    return (f"{lead}\n\nPackaged for {CLIENTS}. Installation commands are in the README inside the package and in "
            f"`plugins/{pid}/` in this repository. Use with Gemini CLI has not been tested.\n\n"
            f"- `{archive.name}`: the plugin, one root folder `{pid}/`\n- `{archive.name}.sha256`: `{digest}`\n\n"
            "MIT license. See the package README for any exceptions.\n")


def published_digests(repo, tag):
    listed = subprocess.run(["gh", "api", f"repos/{repo}/releases/tags/{tag}"], capture_output=True, cwd=REPO)
    if listed.returncode:
        if b"Not Found" in listed.stdout + listed.stderr:
            return None
        raise SystemExit(f"Cannot read release {tag}: {listed.stderr.decode('utf-8', 'replace')}")
    return {a["name"]: a.get("digest") for a in json.loads(listed.stdout)["assets"]}


def drop_unfinished_drafts(repo, tag):
    """`gh release create` uploads to a draft and then publishes it, so a stopped run can leave that draft behind."""
    found = gh("api", "--paginate", f"repos/{repo}/releases?per_page=100", "--jq",
               f'.[] | select(.draft and .tag_name == "{tag}" and .author.login == "github-actions[bot]") | .id')
    for release in found.split():
        gh("api", "--method", "DELETE", f"repos/{repo}/releases/{release}")
        print(f"removed unfinished draft {release} of {tag}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("check", "publish"))
    ap.add_argument("--out")
    args = ap.parse_args()
    out = Path(args.out or tempfile.mkdtemp())
    out.mkdir(parents=True, exist_ok=True)

    entries = json.loads((REPO / CATALOG).read_text("utf-8"))["plugins"]
    listed = {}
    for market in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
        listed[market] = {p["name"] for p in json.loads((REPO / market).read_text("utf-8"))["plugins"]}
    folders = {line.split("/")[1] for line in run("git", "ls-tree", "--name-only", "HEAD", "plugins/").decode().split()}
    failed, new = False, []
    for pid in sorted(folders - OWN_ROUTE):
        files = committed_files(pid)
        version, problems = check(pid, files)
        problems += [f"not listed in {m}" for m, names in listed.items() if pid not in names]
        if pid not in entries:
            problems.append(f"not a tool in {CATALOG}")
        for p in problems:
            failed = True
            print(f"::error::{pid}: {p}")
        entry = entries.get(pid, {})
        if not problems and (entry.get("status"), entry.get("version")) != ("stable", version):
            new.append((pid, version, files, *build(pid, version, files, out)))
    if failed:
        return 1
    for pid, version, _, archive, digest in new:
        print(f"new: {pid} {version} {archive.stat().st_size} bytes sha256 {digest}")
    if not new:
        print("Every plugin version already has its release.")
    if args.mode == "check" or not new:
        return 0

    repo, commit = os.environ["GH_REPO"], run("git", "rev-parse", "HEAD").decode().strip()
    for pid, version, files, archive, digest in new:
        tag = f"{pid}-v{version}"
        if published_digests(repo, tag) is None:
            drop_unfinished_drafts(repo, tag)
            text = out / f"{tag}.md"
            text.write_text(notes(pid, archive, digest, files), encoding="utf-8")
            title = files["README.md"].decode("utf-8").splitlines()[0].removeprefix("# ")
            gh("release", "create", tag, str(archive), f"{archive}.sha256", "--repo", repo, "--target", commit,
               "--title", title, "--notes-file", str(text), "--latest=false")
        found = published_digests(repo, tag) or {}
        if found.get(archive.name) != f"sha256:{digest}" or f"{archive.name}.sha256" not in found:
            raise SystemExit(f"{tag}: GitHub holds {found}, expected sha256:{digest}")
        print(f"published: {tag}")

    # Read the catalogue again, change only the published entries, and save it on main.
    route = f"repos/{repo}/contents/{CATALOG}"
    current = json.loads(gh("api", f"{route}?ref=main"))
    catalog = json.loads(base64.b64decode(current["content"]))
    for pid, version, _, archive, digest in new:
        catalog["plugins"][pid] = {"status": "stable", "version": version, "sha256": digest,
                                   "file": archive.name, "clients": CLIENTS}
    body = {"branch": "main", "sha": current["sha"], "message": "Catalogue: " + ", ".join(f"{n[0]} {n[1]}" for n in new),
            "content": base64.b64encode((json.dumps(catalog, indent=2) + "\n").encode("utf-8")).decode()}
    gh("api", "--method", "PUT", route, "--input", "-", input=json.dumps(body).encode("utf-8"))
    print(f"{CATALOG}: {len(new)} plugin(s) marked stable")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(f"::error::{' '.join(error.cmd[:4])} failed: {error.stderr.decode('utf-8', 'replace').strip()}")

"""Audit a Godot source ZIP against an exact Git tree, including GitHub ZIPs.

Usage from MackejFM checkout:
  python godot/tools/release_audit.py --ref <source-commit> --subtree godot --zip game.zip
  python godot/tools/release_audit.py --ref <playable-commit> --zip game.zip

Read-only. No export or network action; no actual renderer or FPS assertion.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import stat
import unicodedata
import zipfile

RESERVED = re.compile(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?")
BAD_ENDINGS = (".exe", ".dll", ".bat", ".cmd", ".msi")
BAD_COMPONENTS = {".godot", ".git", "..", "."}

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])

def digest_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def validate_path(path):
    if not path or path.startswith("/") or "\\" in path:
        raise ValueError(f"unsafe archive path: {path}")
    for part in path.split("/"):
        if (not part or part.lower() in BAD_COMPONENTS or
                part.endswith((" ", ".")) or RESERVED.fullmatch(part) or
                any(ord(c) < 32 or c in '<>:"|?*' for c in part)):
            raise ValueError(f"invalid Windows/project path: {path}")
    if path.lower().endswith(BAD_ENDINGS):
        raise ValueError(f"executable or library in project: {path}")

def audit(repo, ref, subtree, archive):
    commit = git(repo, "rev-parse", f"{ref}^{{commit}}").decode().strip()
    spec = f"{commit}:{subtree}" if subtree else f"{commit}^{{tree}}"
    tree = git(repo, "rev-parse", spec).decode().strip()
    expected = {}
    for entry in git(repo, "ls-tree", "-r", "-z", tree).split(b"\0"):
        if not entry:
            continue
        meta, rawpath = entry.split(b"\t", 1)
        mode, kind, sha = meta.decode().split()
        path = rawpath.decode("utf-8")
        validate_path(path)
        if kind != "blob" or mode not in {"100644", "100755"}:
            raise ValueError(f"not an ordinary Git file: {path} {mode} {kind}")
        expected[path] = sha
    if not {"project.godot", "main.tscn", "city.gd"} <= expected.keys():
        raise ValueError("Godot project is not at the selected tree root")
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        if bad:
            raise ValueError(f"ZIP CRC failed: {bad}")
        infos = [i for i in z.infolist() if not i.is_dir()]
        paths = {i.filename for i in infos}
        if len(paths) != len(infos):
            raise ValueError("duplicate archive file names")
        root = ""
        if "project.godot" not in paths:
            candidates = [p for p in paths if p.endswith("/project.godot") and p.count("/") == 1]
            if len(candidates) != 1:
                raise ValueError("archive does not have one root project")
            root = candidates[0].removesuffix("project.godot")
            validate_path(root.rstrip("/"))
        seen = set()
        actual = set()
        for i in infos:
            raw = i.filename
            if i.create_system == 3 and stat.S_ISLNK(i.external_attr >> 16):
                raise ValueError(f"symlink in archive: {raw}")
            validate_path(raw)
            if root and not raw.startswith(root):
                raise ValueError(f"outside archive project root: {raw}")
            p = raw[len(root):]
            validate_path(p)
            case = unicodedata.normalize("NFC", p).casefold()
            if case in seen:
                raise ValueError(f"Windows case/normalization collision: {p}")
            seen.add(case)
            if p not in expected or digest_blob(z.read(i)) != expected[p]:
                raise ValueError(f"unexpected file or mismatched Git blob: {p}")
            actual.add(p)
        if actual != expected.keys():
            raise ValueError(f"missing Git files: {sorted(expected.keys()-actual)[:5]}")
    archive_hash = hashlib.sha256()
    with Path(archive).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            archive_hash.update(chunk)
    return {"commit": commit, "tree": tree, "files": len(expected), "archive_bytes": Path(archive).stat().st_size,
            "zip_sha256": archive_hash.hexdigest(),
            "max_relative_path": max(map(len, expected)), "root_prefix": root,
            "verified": "exact Git blobs, CRC, ordinary files, Windows-safe paths; no renderer claim"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--ref", required=True)
    p.add_argument("--subtree", default="")
    p.add_argument("--zip", type=Path, required=True)
    args = p.parse_args()
    print(json.dumps(audit(args.repo, args.ref, args.subtree, args.zip), ensure_ascii=False, indent=2))

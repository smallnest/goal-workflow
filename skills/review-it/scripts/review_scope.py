#!/usr/bin/env python3
"""Create or verify a deterministic Git review snapshot.

Hash committed branch work, staged edits, and unstaged edits separately. Untracked files are hashed separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import subprocess
import sys
from pathlib import Path


def git(root: Path, args: list[str]) -> bytes:
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode != 0:
        message = proc.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git {' '.join(args)} failed: {message}")
    return proc.stdout


def git_text(root: Path, args: list[str]) -> str:
    return git(root, args).decode("utf-8", "replace")


def repo_root() -> Path:
    proc = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError("not inside a Git repository")
    return Path(proc.stdout.strip()).resolve()


def resolve_head(root: Path) -> str:
    return git_text(root, ["rev-parse", "--verify", "HEAD"]).strip()


def resolve_base(root: Path, explicit: str, worktree_only: bool) -> tuple[str, str]:
    if worktree_only:
        ref = "HEAD"
        return ref, resolve_head(root)
    ref = explicit
    if not ref:
        for candidate in ("origin/main", "main", "origin/master", "master"):
            proc = subprocess.run(
                ["git", "rev-parse", "--verify", "--quiet", f"{candidate}^{{commit}}"],
                cwd=root,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            if proc.returncode == 0:
                ref = candidate
                break
    if not ref:
        ref = "HEAD"
    ref_sha = git_text(root, ["rev-parse", "--verify", f"{ref}^{{commit}}"]).strip()
    if ref == "HEAD":
        return ref, ref_sha
    merge_base = git_text(root, ["merge-base", ref_sha, "HEAD"]).strip()
    return ref, merge_base


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> tuple[int, str]:
    if path.is_symlink():
        target = os.readlink(path).encode("utf-8", "surrogateescape")
        return len(target), sha256_bytes(b"symlink\0" + target)
    if not path.is_file():
        raise ValueError(f"unsupported file type: {path}")
    data = path.read_bytes()
    return len(data), sha256_bytes(data)


def build_manifest(root: Path, base_ref: str, base_sha: str, pathspecs=(), patches=None) -> dict[str, object]:
    head_sha = resolve_head(root)
    index_tree = git_text(root, ["write-tree"]).strip()
    layers = {"committed": [base_sha, head_sha], "staged": ["--cached", head_sha], "unstaged": []}
    paths = set()
    hashes = {}
    for name, refs in layers.items():
        args = ["--no-ext-diff", "--no-textconv", "--no-color", *refs, "--", *pathspecs]
        patch = git(root, ["diff", "--binary", *args])
        hashes[name] = sha256_bytes(patch)
        if patches is not None:
            patches[name] = patch.decode("utf-8", "replace")
        names = git(root, ["diff", "--name-only", "-z", *args])
        paths.update(os.fsdecode(path) for path in names.split(b"\0") if path)
    tracked_paths = sorted(paths)
    untracked_raw = git(root, ["ls-files", "--others", "--exclude-standard", "-z", "--", *pathspecs])
    untracked_paths = sorted(os.fsdecode(p) for p in untracked_raw.split(b"\0") if p)
    untracked: list[dict[str, object]] = []
    for rel in untracked_paths:
        full = root / rel
        size, digest = file_digest(full)
        untracked.append({"path": rel, "size": size, "sha256": digest,
                          "type": "symlink" if full.is_symlink() else "file",
                          "mode": stat.S_IMODE(full.lstat().st_mode)})

    core = {
        "index_tree": index_tree,
        "base_sha": base_sha,
        "head_sha": head_sha,
        "diff_sha256": sha256_bytes(json.dumps(hashes, sort_keys=True).encode()),
        "tracked_paths": tracked_paths,
        "untracked": untracked,
    }
    snapshot_hash = sha256_bytes(
        json.dumps(core, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    )
    return {
        **core,
        "schema_version": 3,
        "layer_hashes": hashes,
        "base_ref": base_ref,
        "worktree_dirty": bool(untracked or hashes["staged"] != sha256_bytes(b"")
                               or hashes["unstaged"] != sha256_bytes(b"")),
        "snapshot_hash": snapshot_hash,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Create or verify a deterministic review snapshot")
    parser.add_argument("--base", default="", help="base ref; default detects main/master/origin")
    parser.add_argument("--worktree-only", action="store_true", help="compare against HEAD only")
    parser.add_argument("--check", metavar="MANIFEST", help="verify an existing manifest JSON file")
    parser.add_argument("--check-commit", metavar="MANIFEST", help="compare new commit with reviewed index")
    args = parser.parse_args()

    try:
        root = repo_root()
        if args.check_commit:
            before = json.loads(Path(args.check_commit).read_text())
            tree = git_text(root, ["rev-parse", "HEAD^{tree}"]).strip()
            parents = git_text(root, ["show", "-s", "--format=%P", "HEAD"]).strip()
            matches = tree == before["index_tree"] and parents == before["head_sha"]
            print(json.dumps({"ok": matches, "tree": tree, "expected": before["index_tree"]}))
            return 0 if matches else 1
        if args.check:
            manifest = json.loads(Path(args.check).read_text(encoding="utf-8"))
            expected_base = str(manifest["base_sha"])
            current = build_manifest(root, str(manifest.get("base_ref", expected_base)), expected_base)
            matches = all(manifest.get(k) == v for k, v in current.items())
            print(
                json.dumps(
                    {
                        "ok": matches,
                        "matches": matches,
                        "expected_snapshot_hash": manifest.get("snapshot_hash"),
                        "actual_snapshot_hash": current["snapshot_hash"],
                        "base_sha": current["base_sha"],
                        "head_sha": current["head_sha"],
                        "worktree_dirty": current["worktree_dirty"],
                        "tracked_paths": current["tracked_paths"],
                        "untracked": current["untracked"],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
            return 0 if matches else 1

        base_ref, base_sha = resolve_base(root, args.base, args.worktree_only)
        manifest = build_manifest(root, base_ref, base_sha)
        manifest["repo_root"] = str(root)
        print(json.dumps(manifest, ensure_ascii=False, indent=2))
        return 0
    except (OSError, KeyError, ValueError, RuntimeError, json.JSONDecodeError) as exc:
        print(f"review_scope.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

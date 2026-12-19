#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REVIEW_SCOPE = ROOT / "skills" / "review-it" / "scripts" / "review_scope.py"
UNDERSTAND = ROOT / "skills" / "understand" / "understand.py"
GRAPH_RENDER = ROOT / "skills" / "graph" / "scripts" / "render_graph_html.py"


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def init_repo(repo: Path) -> None:
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "commit.gpgsign", "false")
    (repo / "app.txt").write_text("base\n", encoding="utf-8")
    git(repo, "add", "app.txt")
    git(repo, "commit", "-qm", "base")


class ReviewScopeTests(unittest.TestCase):
    def test_index_changes_hidden_by_worktree_invalidate_review(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            init_repo(repo)
            def snapshot(content):
                (repo / "app.txt").write_text(content)
                git(repo, "add", "app.txt")
                (repo / "app.txt").write_text("base\n")
                return json.loads(subprocess.check_output(
                    [sys.executable, REVIEW_SCOPE, "--worktree-only"], cwd=repo))

            first = snapshot("first")
            second = snapshot("second")
            self.assertNotEqual(first["snapshot_hash"], second["snapshot_hash"])
            self.assertEqual(first["tracked_paths"], ["app.txt"])

    def test_covers_staged_and_untracked_and_detects_later_change(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            repo.mkdir()
            init_repo(repo)
            git(repo, "checkout", "-qb", "feat")
            (repo / "app.txt").write_text("staged\n", encoding="utf-8")
            git(repo, "add", "app.txt")
            (repo / "new.txt").write_text("untracked\n", encoding="utf-8")

            created = subprocess.run(
                [sys.executable, str(REVIEW_SCOPE), "--base", "HEAD"],
                cwd=repo,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(created.returncode, 0, created.stderr)
            manifest = json.loads(created.stdout)
            self.assertEqual(manifest["tracked_paths"], ["app.txt"])
            self.assertEqual([item["path"] for item in manifest["untracked"]], ["new.txt"])
            self.assertTrue(manifest["worktree_dirty"])

            manifest_path = Path(td) / "manifest.json"
            manifest_path.write_text(created.stdout, encoding="utf-8")
            unchanged = subprocess.run(
                [sys.executable, str(REVIEW_SCOPE), "--check", str(manifest_path)],
                cwd=repo,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(unchanged.returncode, 0, unchanged.stdout + unchanged.stderr)

            (repo / "new.txt").write_text("changed\n", encoding="utf-8")
            stale = subprocess.run(
                [sys.executable, str(REVIEW_SCOPE), "--check", str(manifest_path)],
                cwd=repo,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(stale.returncode, 1, stale.stdout + stale.stderr)


class UnderstandSnapshotTests(unittest.TestCase):
    def test_render_warns_when_snapshot_changed_after_scan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            repo.mkdir()
            init_repo(repo)
            (repo / "app.txt").write_text("changed\n", encoding="utf-8")
            scan = subprocess.run(
                [sys.executable, str(UNDERSTAND), "scan"],
                cwd=repo,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(scan.returncode, 0, scan.stderr)
            scan_data = json.loads(scan.stdout)
            self.assertTrue(scan_data["scope"]["headSha"])
            self.assertTrue(scan_data["scope"]["diffHash"])

            (repo / "app.txt").write_text("changed again\n", encoding="utf-8")
            rendered = subprocess.run(
                [sys.executable, str(UNDERSTAND), "render"],
                cwd=repo,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            result = json.loads(rendered.stdout)
            self.assertTrue(any("snapshot changed" in warning for warning in result["warnings"]))


class GraphRenderTests(unittest.TestCase):
    def test_accepts_version2_hard_deps_and_integrated_status(self) -> None:
        state = {
            "version": 2,
            "task": "DAG",
            "repo": "owner/repo",
            "waves": [["a/b"], ["a/c"]],
            "current_wave": 1,
            "nodes": {
                "a/b": {"title": "First", "status": "integrated", "hard_deps": []},
                "a/c": {"title": "Second", "status": "pending", "hard_deps": ["a/b"]},
            },
        }
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "state.json"
            dst = Path(td) / "graph.html"
            src.write_text(json.dumps(state), encoding="utf-8")
            rendered = subprocess.run(
                [sys.executable, str(GRAPH_RENDER), str(src), str(dst)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            html = dst.read_text(encoding="utf-8")
            self.assertIn("Integrated", html)
            self.assertIn("#a/b", html)
            self.assertIn("1/2 completed", html)
            self.assertTrue("n0 --&gt; n1" in html, "expected a Mermaid edge with safe node IDs")
            self.assertIn("class n0 integrated", html)


if __name__ == "__main__":
    unittest.main()

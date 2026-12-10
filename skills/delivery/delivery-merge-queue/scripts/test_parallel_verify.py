import contextlib
import io
import pathlib
import shlex
import subprocess
import tempfile
import unittest

from test_delivery_helper import load_module


class ParallelVerifyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name).resolve()
        self.base = self.root / "base"
        self.task = self.root / "task"
        self.base.mkdir()
        self.git(self.base, "init", "-b", "develop")
        self.git(self.base, "config", "user.name", "Test")
        self.git(self.base, "config", "user.email", "test@example.invalid")
        self.commit(self.base, ".gitignore", "child/\n")
        self.commit(self.base, "shared", "initial")
        self.git(self.base, "worktree", "add", "-b", "feature/topic", str(self.task))
        self.commit(self.task, "feature", "feature")
        self.commit(self.base, "previous", "previous queue item")
        self.child_base = self.base / "child"
        self.child_task = self.task / "child"
        self.child_base.mkdir()
        self.git(self.child_base, "init", "-b", "develop")
        self.git(self.child_base, "config", "user.name", "Test")
        self.git(self.child_base, "config", "user.email", "test@example.invalid")
        self.commit(self.child_base, "initial", "initial")
        self.git(self.child_base, "worktree", "add", "-b", "feature/topic", str(self.child_task))
        self.commit(self.child_task, "feature", "child feature")
        self.commit(self.child_base, "previous", "child baseline moved")
        self.module = load_module()
        self.active = self.root / "active"
        self.finished = self.root / "finished"
        self.child_done = self.root / "child-done"
        self.root_done = self.root / "root-done"
        self.config = {
            "project": {"base_branch": "develop"},
            "queue": {
                "enabled": True,
                "enqueue": "true",
                "claim": f"touch {shlex.quote(str(self.active))}",
                "finish": f"touch {shlex.quote(str(self.finished))}",
            },
            "delivery": {"merge_base": "git merge --ff-only {branch}"},
            "execution": {"parallel_repos": True, "max_parallel": 2},
            "repos": [
                {
                    "name": "child", "path": "child", "merge_base": True,
                    "verify": [self.wait_for(self.child_done, self.root_done)],
                },
                {
                    "name": "root", "path": ".", "role": "root", "merge_base": True,
                    "verify": [self.wait_for(self.root_done, self.child_done)],
                },
            ],
        }

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, cwd, filename, value):
        (cwd / filename).write_text(value)
        self.git(cwd, "add", filename)
        self.git(cwd, "commit", "-m", value)

    def wait_for(self, own, other):
        return (
            f"touch {shlex.quote(str(own))}; "
            f"for i in 1 2 3 4 5 6 7 8 9 10; do "
            f"[ -f {shlex.quote(str(other))} ] && exit 0; sleep 0.1; done; exit 1"
        )

    def run_delivery(self):
        steps = self.module.build_plan_steps(self.config, "feature/topic", None, root=self.task)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.module.run_steps(steps, max_parallel=2)

    def test_parallel_group_verifies_both_repos_before_serial_merge(self):
        self.run_delivery()

        self.assertTrue(self.child_done.exists())
        self.assertTrue(self.root_done.exists())
        self.assertTrue(self.finished.exists())
        self.assertEqual(self.git(self.child_base, "rev-parse", "HEAD"),
                         self.git(self.child_task, "rev-parse", "HEAD"))
        self.assertEqual(self.git(self.base, "rev-parse", "HEAD"),
                         self.git(self.task, "rev-parse", "HEAD"))

    def test_parallel_failure_blocks_every_merge_in_the_group(self):
        self.config["repos"][1]["verify"] = ["false"]
        child_base_head = self.git(self.child_base, "rev-parse", "HEAD")
        root_base_head = self.git(self.base, "rev-parse", "HEAD")

        with self.assertRaises(subprocess.CalledProcessError):
            self.run_delivery()

        self.assertTrue(self.active.exists())
        self.assertFalse(self.finished.exists())
        self.assertEqual(self.git(self.child_base, "rev-parse", "HEAD"), child_base_head)
        self.assertEqual(self.git(self.base, "rev-parse", "HEAD"), root_base_head)


if __name__ == "__main__":
    unittest.main()

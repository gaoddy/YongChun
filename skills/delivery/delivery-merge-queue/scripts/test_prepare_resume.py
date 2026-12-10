import contextlib
import io
import json
import pathlib
import shlex
import subprocess
import tempfile
import unittest

from test_delivery_helper import load_module


class PrepareResumeTests(unittest.TestCase):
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
        self.commit(self.base, ".gitignore", "/.yongchun/logs/\n")
        self.commit(self.base, "shared", "initial")
        self.git(self.base, "worktree", "add", "-b", "feature/topic", str(self.task))
        self.commit(self.task, "feature", "feature")
        self.commit(self.base, "previous", "previous queue item")
        self.module = load_module()
        self.counter = self.root / "verify-count"
        self.finished = self.root / "finished"
        self.config = {
            "project": {"name": "Example", "base_branch": "develop"},
            "queue": {
                "enabled": True,
                "enqueue": "true",
                "claim": "true",
                "release_after_merge": f"touch {shlex.quote(str(self.finished))}",
            },
            "delivery": {"merge_base": "git merge --ff-only {branch}"},
            "worktree": {
                "clean": f"git worktree remove --force {shlex.quote(str(self.task))} && git branch -D {{branch}}",
            },
            "repos": [{
                "name": "root", "path": ".", "role": "root", "merge_base": True,
                "verify": [f"printf x >> {shlex.quote(str(self.counter))}"],
            }],
        }

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, cwd, filename, value):
        (cwd / filename).write_text(value)
        self.git(cwd, "add", filename)
        self.git(cwd, "commit", "-m", value)

    def verify_count(self):
        return self.counter.read_text() if self.counter.exists() else ""

    def prepare(self):
        steps = self.module.build_prepare_steps(self.config, "feature/topic", ["root"], root=self.task)
        with contextlib.redirect_stdout(io.StringIO()):
            baselines = self.module.run_steps(steps)
        path = self.module.write_prepared_snapshot(
            self.config, "feature/topic", ["root"], self.task, baselines,
        )
        return steps, path

    def run_delivery(self, prepared=True):
        steps = self.module.build_plan_steps(self.config, "feature/topic", ["root"], root=self.task)
        initial = {}
        if prepared:
            snapshot = self.module.load_prepared_snapshot(self.config, "feature/topic", ["root"], self.task)
            if snapshot is not None:
                steps, initial = self.module.apply_prepared_snapshot(steps, snapshot)
        with contextlib.redirect_stdout(io.StringIO()):
            self.module.run_steps(steps, initial_baselines=initial)

    def test_prepare_skips_queue_and_merge_and_records_snapshot(self):
        steps, path = self.prepare()

        kinds = [step.kind for step in steps]
        self.assertNotIn("merge-base", kinds)
        self.assertFalse(any(kind.startswith("queue:") for kind in kinds))
        self.assertTrue(path.exists())
        payload = json.loads(path.read_text())
        self.assertEqual(payload["branch"], "feature/topic")
        self.assertEqual(payload["repos"][0]["task_head"], self.git(self.task, "rev-parse", "HEAD"))
        self.assertEqual(payload["repos"][0]["base_head"], self.git(self.base, "rev-parse", "HEAD"))
        self.assertEqual(self.verify_count(), "x")

    def test_run_reuses_fresh_snapshot_and_still_checks_baseline(self):
        self.prepare()
        task_head = self.git(self.task, "rev-parse", "HEAD")
        self.run_delivery()

        self.assertEqual(self.verify_count(), "x")
        self.assertTrue(self.finished.exists())
        self.assertEqual(self.git(self.base, "rev-parse", "HEAD"), task_head)

    def test_logs_queue_timing(self):
        steps = self.module.build_plan_steps(self.config, "feature/topic", ["root"], root=self.task)
        context = {
            "project_root": str(self.base),
            "branch": "feature/topic",
            "base_branch": "develop",
            "repos": ["root"],
        }

        with contextlib.redirect_stdout(io.StringIO()):
            self.module.run_steps(steps, log_context=context)

        log_path = self.base / ".yongchun" / "logs" / "worktree.log"
        records = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
        events = [record for record in records if record["event"].startswith("merge-")]
        self.assertEqual(
            [record["event"] for record in events],
            ["merge-enqueue", "merge-start", "merge-finish"],
        )
        self.assertEqual(events[0]["repos"], ["root"])
        self.assertGreaterEqual(events[1]["wait_ms"], 0)
        finish = events[2]
        for key in ("wait_ms", "merge_ms", "total_ms"):
            self.assertGreaterEqual(finish[key], 0)
        self.assertEqual(finish["commit"], self.git(self.base, "rev-parse", "HEAD"))

    def test_logging_failure_does_not_change_run(self):
        with open(self.base / ".yongchun", "w", encoding="utf-8") as handle:
            handle.write("blocked\n")
        self.commit(self.base, ".yongchun", "blocked\n")
        steps = self.module.build_plan_steps(self.config, "feature/topic", ["root"], root=self.task)
        context = {
            "project_root": str(self.base),
            "branch": "feature/topic",
            "base_branch": "develop",
            "repos": ["root"],
        }

        with contextlib.redirect_stdout(io.StringIO()):
            self.module.run_steps(steps, log_context=context)

        self.assertTrue(self.finished.exists())
        self.assertFalse((self.base / ".yongchun" / "logs").exists())

    def test_changed_task_commit_invalidates_snapshot(self):
        self.prepare()
        self.commit(self.task, "extra", "extra")

        self.assertIsNone(
            self.module.load_prepared_snapshot(self.config, "feature/topic", ["root"], self.task),
        )
        self.run_delivery()
        self.assertEqual(self.verify_count(), "xx")
        self.assertTrue(self.finished.exists())

    def test_changed_base_commit_invalidates_snapshot(self):
        self.prepare()
        self.commit(self.base, "extra", "extra")

        self.assertIsNone(
            self.module.load_prepared_snapshot(self.config, "feature/topic", ["root"], self.task),
        )

    def test_resume_skips_completed_steps(self):
        counter = self.root / "steps"
        state_path = self.root / "state.json"
        state_meta = {"project": "Example", "base_branch": "develop", "config_digest": "digest"}
        first = self.module.Step(kind="verify", repo="root", cwd=str(self.root),
                                 command=f"printf a >> {shlex.quote(str(counter))}")
        failing = self.module.Step(kind="verify", repo="root", cwd=str(self.root),
                                   command=f"printf b >> {shlex.quote(str(counter))} && false")
        steps = [first, failing]

        with self.assertRaises(subprocess.CalledProcessError):
            with contextlib.redirect_stdout(io.StringIO()):
                self.module.run_steps(steps, state_path=state_path, state_meta=state_meta)
        self.assertTrue(state_path.exists())
        self.assertEqual(counter.read_text(), "ab")

        fixed = self.module.Step(kind="verify", repo="root", cwd=str(self.root),
                                 command=f"printf b >> {shlex.quote(str(counter))}")
        resume_state = json.loads(state_path.read_text())
        with contextlib.redirect_stdout(io.StringIO()):
            self.module.run_steps([first, fixed], state_path=state_path, state_meta=state_meta,
                                  resume_state=resume_state)

        self.assertEqual(counter.read_text(), "abb")
        self.assertFalse(state_path.exists())

    def test_resume_rejects_mismatched_steps(self):
        state_meta = {"project": "Example", "base_branch": "develop", "config_digest": "digest"}
        first = self.module.Step(kind="verify", repo="root", cwd=str(self.root), command="true")
        resume_state = {
            "version": self.module.RUN_STATE_VERSION,
            "project": "Example",
            "base_branch": "develop",
            "branch": "feature/topic",
            "config_digest": "digest",
            "completed": [self.module._step_signature(1, first)],
            "baselines": {},
            "manifest": None,
            "merged_commit": "",
            "released": False,
        }
        changed = self.module.Step(kind="verify", repo="root", cwd=str(self.root), command="false")

        with self.assertRaisesRegex(RuntimeError, "does not match"):
            with contextlib.redirect_stdout(io.StringIO()):
                self.module.run_steps([changed], state_meta=state_meta, resume_state=resume_state)

    def test_resume_releases_from_base_checkout_after_task_removal(self):
        config_dir = self.base / ".yongchun"
        config_dir.mkdir()
        config_path = config_dir / "worktree-merge-queue.toml"
        config_path.write_text("test config")
        self.config["__config_path__"] = str(config_path)
        task_head = self.git(self.task, "rev-parse", "HEAD")
        base_head = self.git(self.base, "rev-parse", "HEAD")
        steps = self.module.build_plan_steps(self.config, "feature/topic", ["root"], root=self.task)
        completed = [
            self.module._step_signature(index, step)
            for index, step in enumerate(steps, start=1)
            if step.kind != "queue:release_after_merge"
        ]
        manifest = self.base / ".git" / "delivery-jobs" / "restored.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text(json.dumps({"status": "awaiting-release"}))
        resume_state = {
            "version": self.module.RUN_STATE_VERSION,
            "project": "Example",
            "base_branch": "develop",
            "branch": "feature/topic",
            "config_digest": self.module._config_digest(self.config),
            "completed": completed,
            "baselines": {"root": [base_head, task_head]},
            "manifest": str(manifest),
            "merged_commit": task_head,
            "released": False,
            "queue_times": {"enqueue": 1000.0, "claim": 1005.0},
        }
        self.git(self.base, "worktree", "remove", "--force", str(self.task))
        context = {
            "project_root": str(self.base),
            "branch": "feature/topic",
            "base_branch": "develop",
            "repos": ["root"],
        }

        with contextlib.redirect_stdout(io.StringIO()):
            self.module.run_steps(steps, root=self.task, branch="feature/topic",
                                  resume_state=resume_state, log_context=context)

        self.assertTrue(self.finished.exists())
        self.assertEqual(json.loads(manifest.read_text())["status"], "ready")
        log_path = self.base / ".yongchun" / "logs" / "worktree.log"
        records = [json.loads(line) for line in log_path.read_text().splitlines() if line.strip()]
        finish = [record for record in records if record["event"] == "merge-finish"][-1]
        self.assertEqual(finish["wait_ms"], 5000)
        self.assertIn("merge_ms", finish)
        self.assertIn("total_ms", finish)

    def test_base_worktree_is_found_after_task_worktree_removal(self):
        config_dir = self.base / ".yongchun"
        config_dir.mkdir()
        config_path = config_dir / "worktree-merge-queue.toml"
        config_path.write_text("test config")
        self.config["__config_path__"] = str(config_path)
        self.git(self.base, "worktree", "remove", "--force", str(self.task))

        steps = self.module.build_plan_steps(self.config, "feature/topic", ["root"], root=self.task)

        release = next(step for step in steps if step.kind == "queue:release_after_merge")
        self.assertEqual(release.cwd, str(self.base.resolve()))


if __name__ == "__main__":
    unittest.main()

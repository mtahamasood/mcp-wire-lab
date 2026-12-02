"""Phase 8: the gate's shape. Each Python test module runs in exactly one of G4 and G5.

The gate takes the heavy lock (tools/heavy.py) after G1-G3, and cleans up the run output it made.
No test here runs the real gate: the lock and the cleanup are read from the script, and the
cleanup functions are run on their own by sourcing it.
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts/gate.sh"


class GateTest(unittest.TestCase):
    def test_e2e_runs_once(self) -> None:
        done = subprocess.run([str(GATE), "--list"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        listed = dict(line.split(" ", 1) for line in done.stdout.splitlines())
        unit, e2e = set(listed["G4"].split()), set(listed["G5"].split())
        every = {f"tests.{p.stem}" for p in (ROOT / "tests").glob("test_*.py")}
        self.assertEqual(unit & e2e, set(), "a module runs in both G4 and G5")
        self.assertEqual(unit | e2e, every, "a test module runs in neither gate")
        self.assertEqual(e2e, {m for m in every if m.startswith("tests.test_e2e")})
        self.assertIn("tests.test_gate", unit)
        # The gate runs what --list prints, not its own discovery.
        script = GATE.read_text()
        self.assertNotIn("unittest discover", script)
        self.assertRegex(script, r"gate G4 python3 -m unittest -v \$\(modules unit\)")
        self.assertRegex(script, r"gate G5 python3 -m unittest -v \$\(modules e2e\)")

    def test_ci_uploads_runs_on_failure(self) -> None:
        # Phase 8 D3: a failed CI run keeps each run folder's trace.jsonl and stderr.txt, and
        # nothing else from runs/ (bin/ links point at the runner's interpreters; home/ is the
        # server's). The step is read as text: the gate has no YAML parser.
        workflow = (ROOT / ".github/workflows/ci.yml").read_text().splitlines()
        uses = [i for i, line in enumerate(workflow) if "actions/upload-artifact@" in line]
        self.assertEqual(len(uses), 1, "one upload step")
        start = max(i for i in range(uses[0] + 1) if workflow[i].lstrip().startswith("- "))
        indent = len(workflow[start]) - len(workflow[start].lstrip())
        end = next((i for i in range(start + 1, len(workflow))
                    if workflow[i].strip() and len(workflow[i]) - len(workflow[i].lstrip())
                    <= indent), len(workflow))
        step = [line.strip() for line in workflow[start:end]]
        gate = next(i for i, line in enumerate(workflow)
                    if line.strip() == "- run: scripts/gate.sh")
        self.assertGreater(start, gate, "the upload runs after the gate")
        self.assertIn("if: failure()", step)
        self.assertIn("retention-days: 7", step)
        at = step.index("path: |")
        paths = [line for line in step[at + 1:] if line and ":" not in line]
        self.assertEqual(paths, ["runs/*/trace.jsonl", "runs/*/stderr.txt"])

    def test_usage_states_the_split_and_a_duration(self) -> None:
        done = subprocess.run([str(GATE), "--help"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("tests/test_e2e*.py", done.stdout)
        self.assertRegex(done.stdout, re.compile(r"takes about \d+ minutes"))


class GateLockTest(unittest.TestCase):
    def test_list_takes_no_lock_and_is_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            env = {k: v for k, v in os.environ.items() if k != "MCP_LAB_HEAVY_HELD"}
            env["MCP_LAB_HEAVY_LOCK"] = os.path.join(tmp, "heavy.lock")
            done = subprocess.run([str(GATE), "--list"], cwd=ROOT, env=env, capture_output=True,
                                  text=True, timeout=30)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stderr, "")
            self.assertEqual([line.split()[0] for line in done.stdout.splitlines()], ["G4", "G5"])
            self.assertEqual(os.listdir(tmp), [], "--list touched the lock")

    def test_g1_to_g3_run_before_the_gate_queues_for_the_lock(self) -> None:
        script = GATE.read_text()
        queue = script.index(
            'exec python3 tools/heavy.py run --label "gate $(basename "$PWD")" -- '
            "scripts/gate.sh --after-preflight")
        cheap = [script.index(g) for g in ("gate G1 ", "gate G2 ", "gate G3 uvx", "gate G3 node")]
        self.assertLess(max(cheap), queue)
        self.assertLess(queue, script.index("gate G4 "))
        self.assertRegex(script, r"--after-preflight\) after_preflight=1")

    def test_usage_says_how_the_gate_queues(self) -> None:
        done = subprocess.run([str(GATE), "--help"], cwd=ROOT, capture_output=True, text=True,
                              timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("python3 tools/heavy.py status", done.stdout)
        self.assertIn("MCP_LAB_HEAVY_PRIORITY=high", done.stdout)
        self.assertIn("--after-preflight", done.stdout)


class GateRunsCleanupTest(unittest.TestCase):
    """runs_list and runs_finish, sourced from the gate and run in a temporary directory."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "runs" / "old-run").mkdir(parents=True)
        (self.dir / "runs" / "old-run" / "trace.jsonl").touch()
        (self.dir / "runs" / "old-file").touch()

    def finish(self, status: int) -> subprocess.CompletedProcess[str]:
        body = ('source "$1"; cd "$2"; before=$(runs_list); '
                "mkdir runs/new-run; touch runs/new-run/trace.jsonl runs/new-file; "
                'runs_finish "$3" "$before"')
        return subprocess.run(["bash", "-c", body, "gate-test", str(GATE), str(self.dir),
                               str(status)],
                              capture_output=True, text=True, timeout=30)

    def entries(self) -> list[str]:
        return sorted(p.name for p in (self.dir / "runs").iterdir())

    def test_success_removes_only_the_new_entries(self) -> None:
        done = self.finish(0)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        self.assertEqual(self.entries(), ["old-file", "old-run"])
        self.assertTrue((self.dir / "runs" / "old-run" / "trace.jsonl").exists())

    def test_failure_keeps_new_entries_and_says_how_many(self) -> None:
        done = self.finish(1)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.entries(), ["new-file", "new-run", "old-file", "old-run"])
        self.assertIn("gate: left 2 new entries in runs/ (tools/mutate.py will not start until "
                      "they are removed)", done.stderr)

    def test_no_runs_folder_is_not_an_error(self) -> None:
        body = 'source "$1"; cd "$2"; before=$(runs_list); runs_finish 0 "$before"; echo ok'
        empty = self.dir / "empty"
        empty.mkdir()
        done = subprocess.run(["bash", "-c", body, "gate-test", str(GATE), str(empty)],
                              capture_output=True, text=True, timeout=30)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "ok\n", ""))

    def test_gate_lists_runs_before_g4_and_cleans_up_on_exit(self) -> None:
        script = GATE.read_text()
        listed = script.index("runs_before=$(runs_list)")
        trap = script.index('trap \'status=$?; runs_finish "$status" "$runs_before"')
        self.assertLess(max(listed, trap), script.index("gate G4 "))
        self.assertGreater(min(listed, trap), script.index("exec python3 tools/heavy.py"))


if __name__ == "__main__":
    unittest.main()

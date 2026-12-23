"""Problems met when running the workbench on an ordinary Windows set-up."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from workbench import core

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/buy-side-dd"


def cli(*args, encoding="cp1252"):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
    env["PYTHONIOENCODING"] = encoding
    r = subprocess.run([sys.executable, "-m", "workbench", *map(str, args)], cwd=ROOT, env=env, capture_output=True)
    return r.returncode, json.loads(r.stdout.decode(encoding))


class EverydayUseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "project"

    def described(self, text="Review supplier contracts"):
        (self.root / "brief.md").write_text(text, encoding="utf-8")
        core.describe(self.project, self.root / "brief.md")

    def test_brief_in_any_script_prints_on_a_windows_code_page(self):
        text = "审查保密协议 → flag “change of control”"
        self.described(text)
        for encoding in ("cp1252", "utf-8"):
            code, out = cli("model", self.project, encoding=encoding)
            self.assertEqual((code, out.get("brief")), (0, text))

    def test_steps_out_of_order_name_the_step_to_run(self):
        self.assertIn("describe", cli("model", self.project)[1]["error"])
        self.assertIn("describe", cli("status", self.project)[1]["error"])
        self.described()
        self.assertIn("model", cli("resolve", self.project)[1]["error"])
        core.model(self.project, EXAMPLE / "manifest.json")
        self.assertIn("resolve", cli("build", self.project)[1]["error"])
        self.assertIn("build", cli("rehearse", self.project, "--suite", EXAMPLE / "suite.json")[1]["error"])

    def test_bad_input_files_are_named(self):
        self.described()
        (self.root / "bad.json").write_text("{not json", encoding="utf-8")
        self.assertIn("bad.json", cli("model", self.project, "--manifest", self.root / "bad.json")[1]["error"])
        self.assertIn("none.json", cli("model", self.project, "--manifest", self.root / "none.json")[1]["error"])

    def test_project_folder_can_be_moved(self):
        self.described()
        core.model(self.project, EXAMPLE / "manifest.json")
        core.resolve(self.project)
        candidate = Path(core.build(self.project)["candidate"])
        skill = (candidate / "package/buy-side-dd-review/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("only if you can see it in the text you read", skill)  # live runs invented Word clause numbers
        suite = core.read(EXAMPLE / "suite.json")
        suite["cases"] = [suite["cases"][3]]
        core.write(self.root / "suite.json", suite)
        self.assertTrue(core.rehearse(self.project, self.root / "suite.json")["passed"])
        moved = self.root / "renamed"
        shutil.move(self.project, moved)
        core.review(moved, "approve", "SYNTHETIC reviewer", "SYNTHETIC review", True)
        self.assertTrue(Path(core.release(moved, self.root / "out")["release"]).is_dir())

    def test_description_must_fit_the_skill_format(self):
        self.described()
        manifest = core.read(EXAMPLE / "manifest.json")
        for objective in ("x" * 1100, "Review <all> contracts"):
            core.write(self.root / "m.json", {**manifest, "objective": objective})
            with self.assertRaisesRegex(core.WorkbenchError, "description"):
                core.model(self.project, self.root / "m.json")

    def test_malformed_suite_says_what_is_missing(self):
        self.described()
        core.model(self.project, EXAMPLE / "manifest.json")
        core.resolve(self.project)
        core.build(self.project)
        guide = (ROOT / "skills/legal-eng-workbench/references/manifest-guide.md").read_text(encoding="utf-8")
        suite = json.loads(guide.split("```json\n")[1].split("```")[0])
        self.assertEqual({c["expected"]["status"] for c in suite["cases"]}, {"completed"})
        good = suite["cases"][0]
        for broken, wanted in (({**suite, "cases": []}, "cases"),
                               ({**suite, "cases": [{k: v for k, v in good.items() if k != "expected"}]}, "expected"),
                               ({k: v for k, v in suite.items() if k != "host"}, "host")):
            core.write(self.root / "s.json", broken)
            with self.assertRaisesRegex(core.WorkbenchError, wanted):
                core.rehearse(self.project, self.root / "s.json")

    def test_execution_instructions_show_records_the_runner_accepts(self):
        text = (core.RES / "execution.md").read_text(encoding="utf-8")
        blocks = [json.loads(b.split("```")[0]) for b in text.split("```json\n")[1:]]
        host, result = blocks[0], blocks[1]
        self.assertEqual(host["host"], "claude-code")
        self.assertIsInstance(result["evidence"], list)
        manifest = core.read(EXAMPLE / "manifest.json")
        host["bindings"] = [{**host["bindings"][0], "capability": c} for c in manifest["required_capabilities"]]
        core.write(self.root / "host.json", host)
        blueprint = core.native("validate", EXAMPLE / "manifest.json")["blueprint_hash"]
        started = core.native("start", EXAMPLE / "manifest.json", "--inputs", EXAMPLE / "inputs.json", "--host", self.root / "host.json",
                              "--approve", blueprint, "--actor", "SYNTHETIC", "--evidence", "SYNTHETIC", "--db", self.root / "run.db")
        self.assertEqual(started["status"], "running")


if __name__ == "__main__":
    unittest.main()

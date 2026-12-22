import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from textwrap import dedent

WORKFLOWS = Path(".github/workflows")


class PopularityWorkflowTests(unittest.TestCase):
    def test_triggers(self):
        workflow = (WORKFLOWS / "popularity.yml").read_text()
        source = (WORKFLOWS / "third-party.yml").read_text().splitlines()[0].removeprefix("name: ")
        self.assertIn(f"workflows: ['{source}']", workflow)
        for condition in ("workflow_dispatch:", "branches: [main]", "types: [completed]",
                          "github.event.workflow_run.conclusion == 'success'",
                          "github.event.workflow_run.head_repository.full_name == github.repository"):
            self.assertIn(condition, workflow)

    def test_collection_mode(self):
        workflow = (WORKFLOWS / "popularity-attempt.yml").read_text()
        step = workflow.split("      - id: collect\n")[1].split("      - if:")[0]
        script = dedent(step.split("        run: |\n")[1])
        shell = """
date() { echo 2026-12-13; }
python() {
  if [[ "$1" == -m ]]; then echo "run $*"; else command python3 "$@"; fi
}
"""
        for event, dry, updated, expected in (
            ("workflow_dispatch", False, None, "publish"),
            ("workflow_dispatch", True, "04:00:00", "trial"),
            ("workflow_run", False, None, "trial"),
            ("workflow_run", False, "04:00:00", "publish"),
            ("schedule", False, None, "trial"),
            ("schedule", False, "03:16:59", "publish"),
            ("schedule", False, "03:17:00", "skip"),
        ):
            with self.subTest(event=event, updated=updated), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                if updated:
                    (root / "popularity.json").write_text(json.dumps(
                        {"updated": f"2026-12-13T{updated}Z"}))
                output = root / "output"
                env = dict(os.environ, GITHUB_EVENT_NAME=event, DRY_RUN=str(dry).lower(),
                           GITHUB_RUN_ATTEMPT="2",
                           GITHUB_OUTPUT=str(output), GITHUB_STEP_SUMMARY=str(root / "summary"))
                result = subprocess.run(["bash", "-ec", shell + script], cwd=tmp, env=env,
                                        capture_output=True, text=True, check=True)
                self.assertEqual("run -m scripts.refresh_popularity" in result.stdout, expected != "skip")
                self.assertEqual("--dry-run" in result.stdout, expected == "trial")
                self.assertEqual(output.exists() and output.read_text() == "artifact=popularity-2\n",
                                 expected == "publish")

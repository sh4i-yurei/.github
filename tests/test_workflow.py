import re
import unittest
from pathlib import Path

from ruamel.yaml import YAML


GITHUB = Path(__file__).resolve().parents[1] / ".github"


class WorkflowTest(unittest.TestCase):
    def test_every_action_is_named_by_commit_and_version(self):
        for path in sorted((GITHUB / "workflows").glob("*.yml")):
            used = re.findall(r"^ +(?:- )?uses: (.+)$", path.read_text(), re.MULTILINE)
            self.assertTrue(used, path.name)
            for action in used:
                with self.subTest(file=path.name, action=action):
                    self.assertRegex(
                        action, r"^[\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$"
                    )

    def test_dependabot_keeps_the_actions_current(self):
        path = GITHUB / "dependabot.yml"
        self.assertTrue(path.is_file(), "dependabot.yml is missing")
        settings = YAML(typ="safe").load(path.read_text())
        self.assertEqual(
            settings,
            {
                "version": 2,
                "updates": [
                    {
                        "package-ecosystem": "github-actions",
                        "directory": "/",
                        "schedule": {"interval": "weekly"},
                        "labels": ["dependencies", "type:chore"],
                        "groups": {"actions": {"patterns": ["*"]}},
                    }
                ],
            },
        )


if __name__ == "__main__":
    unittest.main()

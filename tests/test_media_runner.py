"""The CI media checks require ffprobe, including on the prepared PC."""

import pathlib
import re
import unittest

WORKFLOW = pathlib.Path(__file__).resolve().parents[1] / '.github/workflows'


class MediaRunnerTest(unittest.TestCase):
    def setUp(self):
        self.text = (WORKFLOW / 'tests.yml').read_text()

    def test_runner_selection_is_literal_and_limited_to_main(self):
        runner = re.search(r'    runs-on: >-\n((?:      .*\n)+)', self.text)
        self.assertIsNotNone(runner)
        self.assertEqual(
            ' '.join(runner[1].split()),
            "${{ fromJSON(vars.CI_RUNNER == 'self-hosted' && "
            "github.ref == 'refs/heads/main' && "
            "(github.event_name == 'push' || "
            "github.event_name == 'workflow_dispatch') && "
            """'["self-hosted","Linux","X64"]' || '["ubuntu-latest"]') }}""",
        )
        self.assertNotIn('pull_request_target', self.text)

    def test_read_only_no_checkout_credentials_or_shared_package_cache(self):
        self.assertIn('permissions:\n  contents: read\n', self.text)
        self.assertIn('persist-credentials: false', self.text)
        self.assertIn('PYTHONDONTWRITEBYTECODE: "1"', self.text)
        self.assertNotIn('cache:', self.text)
        for action in ('checkout', 'setup-python'):
            self.assertRegex(self.text, rf'actions/{action}@[a-f0-9]{{40}}\b')

    def test_only_hosted_installs_and_every_runner_probes_first(self):
        self.assertEqual(self.text.count('sudo apt-get'), 2)
        self.assertIn(
            "if: runner.environment == 'github-hosted'\n"
            '        run: sudo apt-get update',
            self.text,
        )
        probe = '      - name: Require ffprobe\n        run: ffprobe -version\n'
        self.assertIn(probe, self.text)
        self.assertLess(
            self.text.index(probe), self.text.index('python -m unittest')
        )


if __name__ == '__main__':
    unittest.main()

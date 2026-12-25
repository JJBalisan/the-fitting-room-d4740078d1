"""The CI media checks require ffprobe on every runner."""

import pathlib
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest

WORKFLOW = pathlib.Path(__file__).resolve().parents[1] / '.github/workflows'


class MediaRunnerTest(unittest.TestCase):
    def setUp(self):
        self.text = (WORKFLOW / 'tests.yml').read_text()

    def test_runner_variable_counts_only_while_private(self):
        runner = re.search(r'    runs-on: >-\n((?:      .*\n)+)', self.text)
        self.assertIsNotNone(runner)
        self.assertEqual(
            ' '.join(runner[1].split()),
            '${{ github.event.repository.private && vars.CI_RUNNER || '
            "'ubuntu-latest' }}",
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
        self.assertRegex(
            self.text,
            r"if: runner.environment == 'github-hosted'\n"
            r'        uses: actions/setup-python@',
        )
        self.assertIn(
            "if: runner.environment == 'github-hosted'\n"
            '        run: sudo apt-get update',
            self.text,
        )
        self.assertLess(
            self.text.index('ffprobe -version\n'),
            self.text.index('python3 -m unittest'),
        )

    def test_a_missing_tool_fails_and_is_named(self):
        script = self.text.split('- name: Require tools\n        run: |\n')[1]
        script = textwrap.dedent(script.split('      - ')[0])
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(  # noqa: S603 -- our own workflow text
                [shutil.which('bash'), '-e', '-c', script],
                env={'PATH': folder}, capture_output=True, text=True,
                check=False,
            )  # fmt: skip
        self.assertEqual(result.returncode, 1)
        for tool in ('python3', 'ffprobe'):
            self.assertIn(f'::error::{tool} is not installed', result.stdout)


if __name__ == '__main__':
    unittest.main()

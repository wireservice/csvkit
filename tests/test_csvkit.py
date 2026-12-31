import io
import sys
import unittest
from contextlib import redirect_stdout
from importlib.metadata import version
from unittest.mock import patch

from csvkit.utilities.csvkit import launch_new_instance


class TestCSVKit(unittest.TestCase):
    def get_output(self, args):
        output = io.StringIO()
        with patch.object(sys, 'argv', ['csvkit', *args]), redirect_stdout(output):
            try:
                launch_new_instance()
            except SystemExit:
                pass
        return output.getvalue()

    def test_overview(self):
        output = self.get_output([])

        self.assertIn(f'csvkit {version("csvkit")} provides the following commands:', output)
        self.assertIn('  - csvcut\n', output)
        self.assertIn('  - in2csv\n', output)
        self.assertNotIn('  - csvkit\n', output)

    def test_version(self):
        self.assertEqual(self.get_output(['--version']), f'csvkit {version("csvkit")}\n')

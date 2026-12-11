import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import inventory


class InventoryTests(unittest.TestCase):
    def test_groups_files_recursively_and_does_not_follow_symlinks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'a.TXT').write_bytes(b'abc')
            (root / 'b.txt').write_bytes(b'de')
            (root / 'sub').mkdir()
            (root / 'sub' / 'README').write_bytes(b'x')
            (root / 'link').symlink_to(root / 'a.TXT')
            result, errors = inventory.scan(root)
            self.assertEqual(result['.txt'], {'files': 2, 'bytes': 5})
            self.assertEqual(result['(no extension)'], {'files': 1, 'bytes': 1})
            self.assertFalse(errors)

    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(inventory.scan(Path(temp)), ({}, []))

    def test_invalid_directory(self):
        with self.assertRaises(ValueError):
            inventory.scan(Path('/path/that/does/not/exist'))

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()) as output:
            (Path(temp) / 'x.csv').write_bytes(b'123')
            self.assertEqual(inventory.main([temp, '--json']), 0)
            self.assertEqual(json.loads(output.getvalue())['extensions']['.csv']['bytes'], 3)

    def test_partial_scan_reports_errors(self):
        with tempfile.TemporaryDirectory() as temp:
            def walk(root, followlinks, onerror):
                onerror(PermissionError('permission denied'))
                return iter(())
            with patch('inventory.os.walk', side_effect=walk):
                _, errors = inventory.scan(Path(temp))
            self.assertIn('permission denied', errors[0])


if __name__ == '__main__':
    unittest.main()

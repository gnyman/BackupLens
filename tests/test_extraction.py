import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from backuplens import BackupLens


class ImmediateRoot:
    def after(self, _delay, callback):
        callback()


class ExtractionTests(unittest.TestCase):
    def make_app(self, backup):
        app = BackupLens.__new__(BackupLens)
        app.root = ImmediateRoot()
        app.backup = backup
        app.file_list = [
            ("abc123", "HomeDomain", "Library/example.db", "", "")
        ]
        app.status_var = Mock()
        return app

    @patch("backuplens.messagebox.showinfo")
    def test_extracts_with_domain_like(self, _showinfo):
        backup = Mock()
        app = self.make_app(backup)

        with tempfile.TemporaryDirectory() as destination:
            app._extract_thread(["abc123"], destination)

            backup.extract_file.assert_called_once_with(
                relative_path="Library/example.db",
                domain_like="HomeDomain",
                output_filename=str(
                    Path(destination) / "HomeDomain" / "Library/example.db"
                ),
            )
            self.assertIn("Extracted 1 file", app.status_var.set.call_args.args[0])

    @patch("backuplens.messagebox.showinfo")
    def test_decryption_failure_is_reported_as_error(self, _showinfo):
        backup = Mock()
        backup.extract_file.side_effect = ValueError("unable to decrypt")
        app = self.make_app(backup)

        with tempfile.TemporaryDirectory() as destination:
            app._extract_thread(["abc123"], destination)

            message = app.status_var.set.call_args.args[0]
            self.assertIn("Extracted 0 files", message)
            self.assertIn("1 errors", message)
            self.assertFalse(
                (Path(destination) / "HomeDomain" / "Library/example.db").exists()
            )


if __name__ == "__main__":
    unittest.main()

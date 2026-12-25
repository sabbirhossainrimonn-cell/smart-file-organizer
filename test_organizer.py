import tempfile
import unittest
from pathlib import Path

from organizer import get_category, organize, save_log, undo, unique_destination


class TestOrganizer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make_files(self, *names):
        for name in names:
            (self.folder / name).write_text("test")

    def test_get_category(self):
        self.assertEqual(get_category(Path("photo.JPG")), "Images")
        self.assertEqual(get_category(Path("notes.pdf")), "Documents")
        self.assertEqual(get_category(Path("script.py")), "Code")
        self.assertEqual(get_category(Path("unknown.xyz")), "Other")

    def test_unique_destination(self):
        self.make_files("report.pdf")
        result = unique_destination(self.folder / "report.pdf")
        self.assertEqual(result.name, "report (1).pdf")

    def test_dry_run_does_not_move(self):
        self.make_files("a.png", "b.pdf")
        moves = organize(self.folder, dry_run=True)
        self.assertEqual(len(moves), 2)
        self.assertTrue((self.folder / "a.png").exists())

    def test_organize_moves_files(self):
        self.make_files("a.png", "b.pdf", "c.mp3")
        organize(self.folder)
        self.assertTrue((self.folder / "Images" / "a.png").exists())
        self.assertTrue((self.folder / "Documents" / "b.pdf").exists())
        self.assertTrue((self.folder / "Audio" / "c.mp3").exists())

    def test_undo_restores_files(self):
        self.make_files("a.png", "b.pdf")
        moves = organize(self.folder)
        save_log(self.folder, moves)
        restored = undo(self.folder)
        self.assertEqual(restored, 2)
        self.assertTrue((self.folder / "a.png").exists())
        self.assertFalse((self.folder / "Images").exists())


if __name__ == "__main__":
    unittest.main()

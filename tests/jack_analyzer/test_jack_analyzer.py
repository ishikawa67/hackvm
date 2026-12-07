import unittest
import tempfile
from pathlib import Path

from jack_analyzer.jack_analyzer import JackAnalyzer

class TestJackAnalyzer(unittest.TestCase):

    def test_creates_output_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "Main.jack"
            output_path = Path(temp_dir) / "Main.xml"

            input_path.write_text(
                "class Main {}",
                encoding="utf-8"
            )

            analyzer = JackAnalyzer()
            analyzer.analyze_file(input_path)

            self.assertTrue(output_path.exists())

    def test_generates_correct_xml(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "Main.jack"
            output_path = Path(temp_dir) / "Main.xml"

            input_path.write_text(
                "class Main {}",
                encoding="utf-8"
            )

            analyzer = JackAnalyzer()
            analyzer.analyze_file(input_path)

            actual = output_path.read_text(encoding="utf-8")

            expected = (
                "<class>\n"
                "  <keyword> class </keyword>\n"
                "  <identifier> Main </identifier>\n"
                "  <symbol> { </symbol>\n"
                "  <symbol> } </symbol>\n"
                "</class>\n"
            )

            self.assertEqual(actual, expected)

    def test_raises_error_when_input_file_does_not_exist(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            input_path = Path(temp_dir) / "NotFound.jack"

            analyzer = JackAnalyzer()

            with self.assertRaises(FileNotFoundError):
                analyzer.analyze_file(input_path)
                
if __name__ == "__main__":
    unittest.main()
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parent


def load_script(name: str):
    script_path = ROOT / "scripts" / name
    spec = importlib.util.spec_from_file_location(script_path.stem, script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class AfyaaSchemaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.converter = load_script("convert_book_to_json.py")
        cls.audit = load_script("audit_book_json.py")
        cls.imlaei_entries = cls.load_json("data/أفياء الوحي.imlaei.json")
        cls.uthmani_entries = cls.load_json("data/أفياء الوحي.json")

    @classmethod
    def load_json(cls, relative_path: str):
        return json.loads((ROOT / relative_path).read_text(encoding="utf-8-sig"))

    def test_grouped_entries_preserve_reflection_order_in_array(self):
        verse = "الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ"
        normalized = self.converter.normalized_arabic(verse)
        quran = [{"verse_key": "1:2", "text_imlaei": verse, "normalized": normalized}]
        reflections = [
            {
                "page": 1,
                "verse": verse,
                "reflection": "الأول",
                "forced_references": [],
                "chapter": 1,
            },
            {
                "page": 2,
                "verse": verse,
                "reflection": "الثاني",
                "forced_references": [],
                "chapter": 1,
            },
        ]

        entries, _ = self.converter.grouped_entries(reflections, quran)

        self.assertEqual(entries[0]["reflections"], ["الأول", "الثاني"])
        self.assertNotIn("reflection", entries[0])

    def test_project_data_uses_matching_nonempty_reflection_arrays(self):
        self.assertEqual(len(self.imlaei_entries), 895)
        self.assertEqual(len(self.uthmani_entries), 895)
        self.assertEqual(
            sum(len(entry["reflections"]) for entry in self.imlaei_entries), 1482
        )
        self.assertEqual(
            [entry["reference"] for entry in self.imlaei_entries],
            [entry["reference"] for entry in self.uthmani_entries],
        )
        for entry in self.imlaei_entries + self.uthmani_entries:
            self.assertEqual(set(entry), {"id", "verse", "reflections", "reference"})
            self.assertTrue(entry["reflections"])
            self.assertTrue(
                all(isinstance(text, str) and text for text in entry["reflections"])
            )

    def test_uthmani_conversion_changes_only_quran_blocks(self):
        errors = self.audit.transformed_reflection_errors(
            self.imlaei_entries, self.uthmani_entries
        )

        self.assertEqual(errors, [])

    def test_uthmani_data_passes_structural_and_quran_checks(self):
        quran = self.load_json("data/quran_uthmani.json")
        verses = {
            verse["verse_key"]: verse["text_uthmani"] for verse in quran["verses"]
        }

        structural_errors = self.audit.structural_errors(self.uthmani_entries, verses)
        inline_errors = self.audit.inline_quran_errors(self.uthmani_entries, verses)

        self.assertTrue(all(not errors for errors in structural_errors.values()))
        self.assertEqual(inline_errors, [])

    def test_full_rebuild_matches_canonical_files_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)
            rebuilt_imlaei = output / "أفياء الوحي.imlaei.json"
            rebuilt_uthmani = output / "أفياء الوحي.json"
            subprocess.run(
                [
                    sys.executable,
                    "scripts/convert_book_to_json.py",
                    "book/أفياء الوحي.md",
                    "data/quran_imlaei.json",
                    rebuilt_imlaei,
                    output / "verification.imlaei.json",
                    output / "longest verses.md",
                    "data/verse_corrections.json",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [
                    sys.executable,
                    "scripts/convert_quran_to_uthmani.py",
                    rebuilt_imlaei,
                    "data/quran_imlaei.json",
                    "data/quran_uthmani.json",
                    rebuilt_uthmani,
                    output / "verification.final.json",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            )

            self.assertEqual(
                rebuilt_imlaei.read_bytes(),
                (ROOT / "data/أفياء الوحي.imlaei.json").read_bytes(),
            )
            self.assertEqual(
                rebuilt_uthmani.read_bytes(),
                (ROOT / "data/أفياء الوحي.json").read_bytes(),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

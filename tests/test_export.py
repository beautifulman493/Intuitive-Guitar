import unittest
import os
import tempfile
import io
import contextlib

import numpy as np

import export
import presets
from GuitarTab import GuitarTab

"""This test class was largely generated using OpenAI's ChatGPT 5.1.
test cases were validated by team members"""
class TestExport(unittest.TestCase):
    """
    Tests for the export module:
    - formattedPrint output formatting
    - exportToASCII header/body structure and capo line
    - CSV save/load roundtrip and error handling
    - PDF export creates a non-empty file
    """

    def setUp(self):
        # Snapshot user_chords in case tests modify it
        self.original_user_chords = presets.user_chords.copy()

    def tearDown(self):
        presets.user_chords.clear()
        presets.user_chords.update(self.original_user_chords)

    # ------------------------------------------------------------------
    # formattedPrint
    # ------------------------------------------------------------------

    def test_formatted_print_outputs_numbers_and_dashes(self):
        """formattedPrint should print numeric notes and '-' for empty cells."""
        tab = GuitarTab(strings=2, length=4)
        tab.data[0, 0] = 1
        tab.data[0, 1] = -1
        tab.data[1, 2] = 3

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            export.formattedPrint(tab)
        output = buf.getvalue()

        # Should contain numbers "1" and "3" and some '-' characters
        self.assertIn("1", output)
        self.assertIn("3", output)
        self.assertIn("-", output)

    # ------------------------------------------------------------------
    # exportToASCII
    # ------------------------------------------------------------------

    def test_export_to_ascii_basic_layout_and_capo(self):
        """
        exportToASCII should write a header, optional capo line, and tablines
        with tuning prefixes and '---' or note patterns.
        """
        tab = GuitarTab(strings=6, length=16)
        tab.capo = 2
        # Put a couple of notes in known locations
        tab.data[0, 0] = 3
        tab.data[1, 5] = 7

        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt") as tmp:
            filename = tmp.name

        try:
            export.exportToASCII(tab, filename, notes_per_line=8, min_positions=8)

            with open(filename, "r") as f:
                content = f.read()

            # Header lines
            self.assertIn("Guitar Tab", content)
            self.assertIn("=" * 70, content)

            # Capo line
            self.assertIn("Capo: 2", content)

            # At least one tuning-prefixed line; default high string is 'E '
            # Format is "E |...notes..."
            self.assertRegex(content, r"E\s+\|")

            # Confirm that our specific note values appear somewhere
            self.assertIn("-3-", content)  # fret 3 at some position
            self.assertIn("-7-", content)  # fret 7 at some position

        finally:
            if os.path.exists(filename):
                os.remove(filename)

    # ------------------------------------------------------------------
    # CSV save / load roundtrip
    # ------------------------------------------------------------------

    def test_save_and_load_csv_round_trip(self):
        """
        saveCSV + loadCSV should preserve:
        - number of strings
        - capo
        - tuning
        - tab.data contents
        - user_chords (via header JSON)
        """
        # Original tab
        original = GuitarTab(strings=3, length=5)
        original.capo = 3
        original.tuning = ["C", "G", "C"]
        # Put some notes in the matrix
        original.data[:] = -1
        original.data[0, 0] = 1
        original.data[1, 2] = 5
        original.data[2, 4] = 7

        # Populate user_chords to test JSON round-trip
        presets.user_chords.clear()
        presets.user_chords["Csus2"] = [0, 3, 5]
        presets.user_chords["EmptyChord"] = [-1, -1, -1]

        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
            filename = tmp.name

        try:
            # Save
            export.saveCSV(original, filename)

            # Load into a fresh tab
            loaded = GuitarTab(strings=1, length=1)  # will be overwritten
            result = export.loadCSV(loaded, filename)

            self.assertIsInstance(result, dict)
            self.assertEqual(result["num_strings"], 3)
            self.assertEqual(result["capo"], 3)
            self.assertEqual(result["tuning"], ["C", "G", "C"])

            # Check tab structure
            self.assertEqual(loaded.strings, 3)
            self.assertEqual(loaded.length, 5)
            np.testing.assert_array_equal(loaded.data, original.data)

            # Check that presets.user_chords was updated from header JSON
            self.assertIn("Csus2", presets.user_chords)
            self.assertIn("EmptyChord", presets.user_chords)
            self.assertEqual(presets.user_chords["Csus2"], [0, 3, 5])

        finally:
            if os.path.exists(filename):
                os.remove(filename)

import io
import contextlib

def test_load_csv_nonexistent_file_returns_false(self):
    """loadCSV should return False when the file does not exist."""
    tab = GuitarTab()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        result = export.loadCSV(tab, "this_file_should_not_exist_12345.csv")
    self.assertFalse(result)


    def test_load_csv_invalid_header_returns_false(self):
        """
        If the header line is malformed (non-numeric strings or capo),
        loadCSV should catch ValueError and return False.
        """
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv", mode="w") as tmp:
            filename = tmp.name
            # Write an invalid header (strings and capo must be ints)
            tmp.write("not_an_int another_bad_field E/A/D\n")
            # Minimal numeric data row
            tmp.write("1 2 3\n")

        try:
            tab = GuitarTab()
            result = export.loadCSV(tab, filename)
            self.assertFalse(result)
        finally:
            if os.path.exists(filename):
                os.remove(filename)

    def test_load_csv_empty_file_returns_false(self):
        """An empty file should cause loadCSV to return False with a friendly message."""
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
            filename = tmp.name
            # No content written

        try:
            tab = GuitarTab()
            result = export.loadCSV(tab, filename)
            self.assertFalse(result)
        finally:
            if os.path.exists(filename):
                os.remove(filename)

    # ------------------------------------------------------------------
    # PDF export
    # ------------------------------------------------------------------

    def test_export_to_pdf_creates_nonempty_file(self):
        """
        export_to_PDF should write a valid PDF file that exists and
        has non-zero size. We do not parse the PDF content here.
        """
        tab = GuitarTab(strings=6, length=10)
        tab.capo = 0
        tab.data[:] = -1
        tab.data[0, 0] = 3
        tab.data[1, 1] = 5

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            filename = tmp.name

        try:
            export.export_to_PDF(tab, filename)
            self.assertTrue(os.path.exists(filename))
            self.assertGreater(os.path.getsize(filename), 0)
        finally:
            if os.path.exists(filename):
                os.remove(filename)


if __name__ == "__main__":
    unittest.main()

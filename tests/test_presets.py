import unittest
import copy

import presets

"""This test class was largely generated using OpenAI's ChatGPT 5.1.
test cases were validated by team members"""
class TestPresets(unittest.TestCase):
    """
    Tests for the presets module:
    - tuning_presets structure and sizes
    - notesReference ordering and uniqueness
    - symbol_display / symbols consistency
    - scaling behavior (set_scale, scale_size)
    - findTransposeDistance correctness
    - help_subjects and user_chords basic invariants
    """

    def setUp(self):
        # Snapshot global mutable state so we can restore it after each test
        self.original_scale = presets.scale
        self.original_reference_height = presets.reference_screen_height
        self.original_ui_size = presets.ui_size.copy()
        self.original_user_chords = presets.user_chords.copy()

    def tearDown(self):
        # Restore globals so tests do not interfere with each other
        presets.scale = self.original_scale
        presets.reference_screen_height = self.original_reference_height

        presets.ui_size.clear()
        presets.ui_size.update(self.original_ui_size)

        presets.user_chords.clear()
        presets.user_chords.update(self.original_user_chords)

    # ------------------------------------------------------------------
    # Tuning presets structure
    # ------------------------------------------------------------------

    def test_tuning_presets_have_entries_for_6_7_8_strings(self):
        """tuning_presets should have top-level keys for 6, 7, and 8 strings."""
        for num_strings in (6, 7, 8):
            self.assertIn(num_strings, presets.tuning_presets)
            self.assertIsInstance(presets.tuning_presets[num_strings], dict)

    def test_tuning_presets_standard_tuning_lengths_match_string_count(self):
        """All non-Custom tuning presets must have length equal to the string count."""
        for num_strings, presets_dict in presets.tuning_presets.items():
            for name, tuning in presets_dict.items():
                if name == "Custom":
                    # Custom starts empty and is filled at runtime
                    self.assertIsInstance(tuning, list)
                    continue
                self.assertIsInstance(tuning, list, msg=f"{name} tuning should be a list")
                self.assertEqual(
                    len(tuning),
                    num_strings,
                    msg=f"{name} tuning length should equal string count {num_strings}",
                )
                for note in tuning:
                    self.assertIsInstance(note, str)
                    # All note names should be in the 12-tone reference set
                    # (This covers things like 'A', 'A#', 'G#', etc.)
                    self.assertIn(
                        note.replace("♯", "#"),  # be tolerant of possible sharp symbols
                        presets.notesReference,
                        msg=f"Note {note} not found in notesReference",
                    )

    # ------------------------------------------------------------------
    # Note reference
    # ------------------------------------------------------------------

    def test_notes_reference_is_twelve_unique_notes(self):
        """notesReference should contain 12 unique note names."""
        nr = presets.notesReference
        self.assertEqual(len(nr), 12)
        self.assertEqual(len(set(nr)), 12)

    # ------------------------------------------------------------------
    # Symbols and symbol_display consistency
    # ------------------------------------------------------------------

    def test_symbol_display_and_symbols_are_consistent(self):
        """
        Each symbol code in symbol_display should appear in symbols list,
        and the mapping should be consistent.
        """
        codes_from_display = set(presets.symbol_display.keys())
        codes_from_symbols = {code for (_, code) in presets.symbols}

        # All display codes must exist in the symbols list
        self.assertTrue(
            codes_from_display.issubset(codes_from_symbols),
            msg="Codes in symbol_display must also appear in symbols list",
        )

        # And vice versa (if you want strict equality):
        self.assertEqual(
            codes_from_display,
            codes_from_symbols,
            msg="Symbol codes in both structures should match exactly",
        )

        # Check that the character mapping is correct both ways
        for symbol_char, code in presets.symbols:
            self.assertIn(code, presets.symbol_display)
            self.assertEqual(
                presets.symbol_display[code],
                symbol_char,
                msg=f"symbol_display[{code}] should be '{symbol_char}'",
            )

    # ------------------------------------------------------------------
    # Scaling behavior
    # ------------------------------------------------------------------

    def test_set_scale_scales_ui_size_proportionally(self):
        """
        set_scale should multiply all ui_size entries by screen_height/reference_screen_height
        and update the global scale.
        """
        original_ui = copy.deepcopy(presets.ui_size)
        original_ref = presets.reference_screen_height

        new_height = original_ref * 1.5  # enlarge by 50 percent
        presets.set_scale(new_height)

        # scale should reflect new_height / original_ref
        expected_scale = new_height / original_ref
        self.assertAlmostEqual(presets.scale, expected_scale)

        # Each ui_size entry should have been multiplied (with int rounding)
        for key, original_value in original_ui.items():
            expected_value = int(original_value * expected_scale)
            self.assertEqual(
                presets.ui_size[key],
                expected_value,
                msg=f"ui_size['{key}'] not scaled correctly",
            )

        # reference_screen_height should now be the new_height
        self.assertEqual(presets.reference_screen_height, new_height)

    def test_set_scale_idempotent_for_same_height(self):
        """
        Calling set_scale twice with the same height should not further change ui_size.
        This relies on the fact that reference_screen_height is updated on each call.
        """
        original_ui = copy.deepcopy(presets.ui_size)
        height = presets.reference_screen_height

        presets.set_scale(height)  # scale factor = 1.0, should not change values
        ui_after_first = copy.deepcopy(presets.ui_size)

        presets.set_scale(height)  # again factor = 1.0
        ui_after_second = copy.deepcopy(presets.ui_size)

        self.assertEqual(original_ui, ui_after_first)
        self.assertEqual(ui_after_first, ui_after_second)

    def test_scale_size_uses_current_scale(self):
        """scale_size should simply multiply by the current global scale and cast to int."""
        presets.scale = 2.0
        self.assertEqual(presets.scale_size(10), 20)

        presets.scale = 0.5
        self.assertEqual(presets.scale_size(10), 5)

    # ------------------------------------------------------------------
    # Transpose distance
    # ------------------------------------------------------------------

    def test_findTransposeDistance_simple_upward_intervals(self):
        """Check some simple positive intervals (shortest path)."""
        # notesReference = ("A","A#","B","C","C#","D","D#","E","F","F#","G","G#")
        self.assertEqual(presets.findTransposeDistance("A", "B"), 2)
        self.assertEqual(presets.findTransposeDistance("A", "C"), 3)
        self.assertEqual(presets.findTransposeDistance("E", "F"), 1)
        self.assertEqual(presets.findTransposeDistance("E", "F#"), 2)

    def test_findTransposeDistance_wrap_and_direction(self):
        """
        When an interval > 6 semitones appears, the function should go the other way
        by subtracting 12 to get the shorter negative distance.
        """
        # C -> A: raw diff = (A - C) % 12 = (0 - 3) % 12 = 9 -> 9 > 6, so 9 - 12 = -3
        self.assertEqual(presets.findTransposeDistance("C", "A"), -3)

        # E -> D: (D - E) % 12 = (5 - 7) % 12 = 10 -> 10 > 6 -> 10 - 12 = -2
        self.assertEqual(presets.findTransposeDistance("E", "D"), -2)

        # G# -> G: (G - G#) % 12 = (10 - 11) % 12 = 11 -> 11 > 6 -> 11 - 12 = -1
        self.assertEqual(presets.findTransposeDistance("G#", "G"), -1)

    def test_findTransposeDistance_zero_for_same_note(self):
        """Transposing a note to itself should give distance 0."""
        for note in presets.notesReference:
            self.assertEqual(
                presets.findTransposeDistance(note, note),
                0,
                msg=f"Distance {note}->{note} should be 0",
            )

    # ------------------------------------------------------------------
    # Help subjects and user_chords
    # ------------------------------------------------------------------

    def test_help_subjects_contain_expected_keys(self):
        """help_subjects should define help text for all main categories."""
        expected_keys = {
            "General",
            "Symbols",
            "Copy and Paste",
            "Tuning",
            "Chord Presets",
        }
        for key in expected_keys:
            self.assertIn(key, presets.help_subjects)
            self.assertIsInstance(presets.help_subjects[key], str)
            self.assertGreater(len(presets.help_subjects[key]), 0)

    def test_user_chords_initially_empty_dict(self):
        """user_chords should start as an empty dict and be mutable."""
        self.assertIsInstance(presets.user_chords, dict)
        self.assertEqual(len(presets.user_chords), 0)

        presets.user_chords["TestChord"] = [0, 2, 2, 1, 0, 0]
        self.assertIn("TestChord", presets.user_chords)


if __name__ == "__main__":
    unittest.main()

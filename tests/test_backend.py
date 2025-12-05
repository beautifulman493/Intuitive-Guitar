import unittest
import numpy as np
from GuitarTab import GuitarTab

"""This test class was largely generated using OpenAI's ChatGPT 5.1.
test cases were validated by team members"""
class TestGuitarTabDetailed(unittest.TestCase):
    """
    Comprehensive unit test suite for the GuitarTab backend.
    These tests emphasize correctness, robustness, edge-case behavior,
    data-structure integrity, and expected failure modes.
    """

    # ---------------------------------------------------------
    # Initialization
    # ---------------------------------------------------------

    def setUp(self):
        """Create a fresh GuitarTab before every test."""
        self.tab = GuitarTab()

    def test_initial_state(self):
        """Verify all default constructor fields and array values."""
        self.assertEqual(self.tab.strings, 6)
        self.assertEqual(self.tab.length, 184)
        self.assertEqual(self.tab.capo, 0)
        self.assertEqual(self.tab.curr, [(0, 0)])
        self.assertEqual(self.tab.tuning, ['E', 'A', 'D', 'G', 'B', 'E'])
        self.assertTrue(np.all(self.tab.data == -1))
        self.assertEqual(self.tab.data.shape, (6, 184))

    # ---------------------------------------------------------
    # Tuning
    # ---------------------------------------------------------

    def test_set_tuning_valid(self):
        """Ensure tuning updates when the list matches string count."""
        new_tuning = ['D', 'G', 'C', 'F', 'A', 'D']
        self.tab.setTuning(new_tuning)
        self.assertEqual(self.tab.tuning, new_tuning)

    def test_set_tuning_invalid_length(self):
        """Ensure incorrect tuning lengths raise ValueError."""
        with self.assertRaises(ValueError):
            self.tab.setTuning(['E', 'A'])

        with self.assertRaises(ValueError):
            self.tab.setTuning(['E'] * 7)

    def test_get_tuning_correct_reversed_indexing(self):
        """
        getTuning returns reversed order matching tab notation.
        string_index=0 should return highest string.
        """
        self.assertEqual(self.tab.getTuning(0), 'E')
        self.assertEqual(self.tab.getTuning(1), 'B')
        self.assertEqual(self.tab.getTuning(5), 'E')
        self.assertEqual(self.tab.getTuning(10), '')

    # ---------------------------------------------------------
    # Current coordinate behavior
    # ---------------------------------------------------------

    def test_curr_coords_are_copied(self):
        """Modifying returned list must not affect internal storage."""
        coords = self.tab.getCurrCoords()
        coords.append((3, 12))
        self.assertEqual(self.tab.curr, [(0, 0)])

    def test_empty_curr_behavior(self):
        """If curr is cleared manually, addNote should return -1."""
        self.tab.curr = []
        self.assertEqual(self.tab.addNote(5), -1)

    # ---------------------------------------------------------
    # addNote core behaviors
    # ---------------------------------------------------------

    def test_add_single_note(self):
        """Basic addNote inserts note at selected coordinate."""
        self.tab.addNote(7)
        self.assertEqual(self.tab.data[0, 0], 7)

    def test_add_note_negative_values_preserved(self):
        """
        Even negative values (except -1) should be stored.
        This helps model bends, special notation, etc.
        """
        self.tab.addNote(-5)
        self.assertEqual(self.tab.getNote(0, 0), -5)

    def test_add_multiple_notes_valid(self):
        """Multiple selected cells require equal-length note list."""
        self.tab.curr = [(0, 0), (1, 10), (5, 30)]
        self.tab.addNote([3, 6, 9])
        self.assertEqual(self.tab.data[0, 0], 3)
        self.assertEqual(self.tab.data[1, 10], 6)
        self.assertEqual(self.tab.data[5, 30], 9)

    def test_add_multiple_notes_invalid_length(self):
        """Ensure mismatch note list size throws ValueError."""
        self.tab.curr = [(0, 0), (1, 4)]
        with self.assertRaises(ValueError):
            self.tab.addNote([3])

    # ---------------------------------------------------------
    # Length extension and doubling
    # ---------------------------------------------------------

    def test_extend_length_has_correct_size_and_content(self):
        """extendLength must preserve existing notes."""
        self.tab.addNote(4)
        old_data = np.copy(self.tab.data)
        self.tab.extendLength(50)
        self.assertEqual(self.tab.length, 184 + 50)
        np.testing.assert_array_equal(self.tab.data[:, :184], old_data)

    def test_double_length_has_correct_size_and_content(self):
        """doubleLength must double size but preserve all values."""
        self.tab.addNote(10)
        old_length = self.tab.length
        old_data = np.copy(self.tab.data)

        self.tab.doubleLength()
        self.assertEqual(self.tab.length, old_length * 2)
        np.testing.assert_array_equal(self.tab.data[:, :old_length], old_data)

    def test_add_note_triggers_extendLength(self):
        """Column near boundary triggers auto-extension using extendLength."""
        self.tab.curr = [(0, self.tab.length - 1)]
        old_length = self.tab.length
        self.tab.addNote(5)
        self.assertGreater(self.tab.length, old_length)
        self.assertEqual(self.tab.data[0, old_length - 1], 5)

    def test_add_note_triggers_doubleLength_if_far_outside(self):
        """If a note is added far beyond existing columns, doubleLength occurs repeatedly."""
        target_column = self.tab.length + 500
        self.tab.curr = [(0, target_column)]
        self.tab.addNote(9)
        self.assertTrue(self.tab.length > target_column)
        self.assertEqual(self.tab.data[0, target_column], 9)

    # ---------------------------------------------------------
    # Removing notes
    # ---------------------------------------------------------

    def test_remove_curr_note(self):
        """Basic removal sets value back to -1."""
        self.tab.addNote(8)
        self.tab.removeCurrNote()
        self.assertEqual(self.tab.data[0, 0], -1)

    # ---------------------------------------------------------
    # getNote behavior
    # ---------------------------------------------------------

    def test_get_note_returns_int(self):
        """getNote must always return an int, not numpy float."""
        self.tab.addNote(12)
        value = self.tab.getNote(0, 0)
        self.assertIsInstance(value, int)
        self.assertEqual(value, 12)

    # ---------------------------------------------------------
    # Transposition
    # ---------------------------------------------------------

    def test_transpose_string_simple(self):
        """Transposition subtracts distance and clamps at -1."""
        self.tab.data[0, 0] = 7
        self.tab.data[0, 1] = 3
        self.tab.transposeString(0, 2)
        self.assertEqual(self.tab.data[0, 0], 5)
        self.assertEqual(self.tab.data[0, 1], 1)

    def test_transpose_clamped_negative(self):
        """Ensure notes never drop below -1 after transposition."""
        self.tab.data[0, 0] = 1
        self.tab.transposeString(0, 5)
        self.assertEqual(self.tab.data[0, 0], -1)

    def test_transpose_ignores_special_values(self):
        """
        Transpose should not modify values >= 100.
        These may represent symbols or control codes.
        """
        self.tab.data[0, 0] = 105
        self.tab.transposeString(0, 3)
        self.assertEqual(self.tab.data[0, 0], 105)

    # ---------------------------------------------------------
    # Cloning functionality
    # ---------------------------------------------------------

    def test_create_copy_independence(self):
        """Cloned tab must not share data references with original."""
        self.tab.addNote(4)
        clone = self.tab.createCopy()
        self.assertTrue(np.array_equal(clone.data, self.tab.data))

        clone.data[0, 0] = 99
        self.assertNotEqual(clone.data[0, 0], self.tab.data[0, 0])

    def test_clone_preserves_tuning_and_capo(self):
        """Clone should retain structural metadata."""
        self.tab.capo = 3
        self.tab.setTuning(['C', 'G', 'C', 'F', 'A', 'D'])
        clone = self.tab.createCopy()

        self.assertEqual(clone.capo, 3)
        self.assertEqual(clone.tuning, ['C', 'G', 'C', 'F', 'A', 'D'])

    # ---------------------------------------------------------
    # Chord insertion
    # ---------------------------------------------------------

    def test_insert_chord_basic(self):
        """Chord inserts notes on all strings at current column."""
        chord = [0, 2, 2, 1, 0, 0]
        result = self.tab.insertChord(chord)
        self.assertTrue(result)
        col = self.tab.curr[0][1]

        for i in range(6):
            self.assertEqual(self.tab.data[i, col], chord[i])

    def test_insert_chord_fails_multiple_selection(self):
        """insertChord must fail if more than one coord is selected."""
        self.tab.curr = [(0, 0), (1, 0)]
        old = np.copy(self.tab.data)
        result = self.tab.insertChord([1, 2, 3])
        self.assertFalse(result)
        np.testing.assert_array_equal(self.tab.data, old)

    def test_insert_chord_auto_extend(self):
        """Chord inserted near boundary must extend array if needed."""
        self.tab.curr = [(0, self.tab.length - 1)]
        chord = [1] * self.tab.strings
        old_length = self.tab.length
        self.tab.insertChord(chord)
        self.assertGreater(self.tab.length, old_length)

    # ---------------------------------------------------------
    # giveCurrentChord behavior
    # ---------------------------------------------------------

    def test_give_current_chord_empty(self):
        """If no notes exist, return False."""
        self.assertFalse(self.tab.giveCurrentChord())

    def test_give_current_chord_populated(self):
        """Return full chord list when notes exist."""
        col = self.tab.curr[0][1]
        self.tab.data[0, col] = 5
        self.tab.data[2, col] = 9

        chord = self.tab.giveCurrentChord()
        self.assertIsInstance(chord, list)
        self.assertEqual(len(chord), self.tab.strings)
        self.assertEqual(chord[0], 5)
        self.assertEqual(chord[2], 9)

    def test_give_current_chord_multiple_coords(self):
        """Should return False if more than one coordinate is selected."""
        self.tab.curr = [(0, 0), (1, 0)]
        self.assertFalse(self.tab.giveCurrentChord())

    # ---------------------------------------------------------
    # Backspace behavior
    # ---------------------------------------------------------

    def test_backspace_multidigit_and_special_cases(self):
        """
        Multi-digit notes (10–99) should be truncated.
        Single-digit notes cleared.
        Values >=100 cleared.
        """
        self.tab.curr = [(0, 0), (1, 0), (2, 0)]
        self.tab.data[0, 0] = 42
        self.tab.data[1, 0] = 8
        self.tab.data[2, 0] = 111

        self.tab.backspaceAllCells()

        self.assertEqual(self.tab.data[0, 0], 4)
        self.assertEqual(self.tab.data[1, 0], -1)
        self.assertEqual(self.tab.data[2, 0], -1)

    def test_backspace_does_not_affect_other_strings(self):
        """Only the selected coordinates should change."""
        self.tab.data[3, 0] = 7
        self.tab.backspaceAllCells()
        self.assertEqual(self.tab.data[3, 0], 7)


if __name__ == '__main__':
    unittest.main()

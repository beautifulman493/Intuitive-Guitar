"""Contains many dictionaries such as tunings and ui sizes. The sizes are all scaled
by resolution, to stay constant regardless of what resolution the user has. """

tuning_presets = {
            6: {
                "Standard": ['E', 'A', 'D', 'G', 'B', 'E'],
                "Eb Standard": ['D#', 'G#', 'C#', 'F#', 'A#', 'D#'],
                "D Standard": ['D', 'G', 'C', 'F', 'A', 'D'],
                "C Standard": ['C', 'F', 'A#', 'D#', 'G', 'C'],
                "B Standard": ['B', 'E', 'A', 'D', 'F#', 'B'],
                "Drop D": ['D', 'A', 'D', 'G', 'B', 'E'],
                "Drop C#": ['C#', 'G#', 'C#', 'F#', 'A#', 'D#'],
                "Drop C": ['C', 'G', 'C', 'F', 'A', 'D'],
                "Drop B": ['B', 'F#', 'B', 'E', 'G#', 'C#'],
                "Open D": ['D', 'A', 'D', 'F#', 'A', 'D'],
                "Open G": ['D', 'G', 'D', 'G', 'B', 'D'],
                "Open E": ['E', 'B', 'E', 'G#', 'B', 'E'],
                "Open A": ['E', 'A', 'E', 'A', 'C#', 'E'],
                "Open C": ['C', 'G', 'C', 'G', 'C', 'E'],
                "DADGAD": ['D', 'A', 'D', 'G', 'A', 'D'],
                "Double Drop D": ['D', 'A', 'D', 'G', 'B', 'D'],
                "Custom": []
            },

            7: {
                "Standard": ['B', 'E', 'A', 'D', 'G', 'B', 'E'],
                "Drop A": ['A', 'E', 'A', 'D', 'G', 'B', 'E'],
                "Drop G#": ['G#', 'E', 'A', 'D', 'G', 'B', 'E'],
                "Drop G": ['G', 'D', 'G', 'C', 'F', 'A', 'D'],
                "A Standard": ['A', 'D', 'G', 'C', 'F', 'A', 'D'],
                "G Standard": ['G', 'C', 'F', 'A#', 'D', 'G', 'C'],
                "Open A": ['A', 'E', 'A', 'E', 'A', 'C#', 'E'],
                "Open G": ['G', 'D', 'G', 'D', 'G', 'B', 'D'],
                "Custom": []
            },

            8: {
                "Standard": ['F#', 'B', 'E', 'A', 'D', 'G', 'B', 'E'],
                "Drop E": ['E', 'B', 'E', 'A', 'D', 'G', 'B', 'E'],
                "Drop F": ['F', 'C', 'F', 'A#', 'D#', 'G', 'C', 'F'],
                "Drop D#": ['D#', 'A#', 'D#', 'G#', 'C#', 'F#', 'A#', 'D#'],
                "E Standard": ['E', 'A', 'D', 'G', 'C', 'F', 'A', 'D'],
                "F Standard": ['F', 'A#', 'D#', 'G#', 'C#', 'F#', 'A#', 'D#'],
                "Open F": ['F', 'C', 'F', 'C', 'F', 'A', 'C', 'F'],
                "Custom": []
            }
        }
user_chords = {} # user defines these chords, so it will start blank 
notesReference = ("A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#")
symbol_display = {
                            100: "b",
                            101: "h", 
                            102: "p",
                            103: "/",
                            104: "\\",
                            105: "~"
                        }
symbols = [
            ("b", 100),
            ("h", 101),
            ("p", 102),
            ("/", 103),
            ("\\", 104),
            ("~", 105)
        ]
scale = 1.0
reference_screen_height = 1080
ui_size = {
      "cell_size_x": 40,
      "cell_size_y": 30,
      "segment_spacing": 40,
      "cell_font_size": 10,
      "tuning_label_font_size": 12,
      "button_font_size": 12,
      "symbol_font": 11,
      "undo_redo_icon": 38,
      "help_icon": 48,
      "symbol_button": 28,
      "canvas_frame_border": 3,
      "chord_selection": 10,
      "help_font": 10,
      "help_char_num": 60,
      "capo_indicator": 10,
      "modal_offset": 100,
      "small_font": 10
}
colors = {
      "button_grey": "#878787",
      "dark_grey": "#595959",
      "select": "#87CEEB",
      "cell": "#585959",
      "light_grey": "#c5c5c5"
}
padding = {
      "symbol_frame": 5,
      "symbol": 3,
      "canvas_frame": 5,
      "insert_chord": 10,
      "end_widget": 15,
      "undo_redo": 10,
      "control_pane_y": 5,
      "chord_frame": 50,
      "chord_spacing": 15,
      "tuning_widget": 50,
      "button": 20
}

def set_scale(screen_height):
        global scale
        global reference_screen_height
        scale = screen_height/reference_screen_height
        for i in ui_size:
            ui_size[i] = int(ui_size[i]*scale)
        # allows it to rescale later correctly. I don't think we'll ever actually do this
        # but I'm putting it here in case something changes. 
        reference_screen_height = screen_height
        print("SCALE:", scale)

def scale_size(base_size):
      """helper method for scaling"""
      return int(base_size * scale)
      
def findTransposeDistance(srcNote, targetNote):
        srcIndex = notesReference.index(srcNote)
        targetIndex = notesReference.index(targetNote)
        distance = (targetIndex - srcIndex) % 12 
        if distance > 6: # would be transposing wrong way 
            distance -= 12 
        return distance

help_subjects = {
      "General": "First select the cells that you want to insert to, you "
      "can do this by either clicking on a cell, or dragging a box around "
      "the desired cell. To insert, simply type the desired fret number. "
      "You can use backspace to go back, and delete to remove the number entirely. ",

      "Symbols": "The symbols can be typed by either using the buttons on screen, or"
      " the corresponding keys. \n\nLegend:\nb - bend\nh - hammer on\np - pull off\n"
      "/ - slide up\n\\ - slide down\n~ - vibrato",

      "Copy and Paste": "You can copy or cut by using the respective hotkeys (ctrl+c)"
      " and (ctrl+x) or the edit menu, and it will copy the current selection. You can"
      " paste with (ctrl+v) or the edit menu. When pasting, keep in mind that it will "
      "paste from the top left, so if you copy from the top string down, then paste from"
      " the top string. This functionality allows you to paste things on lower strings.",

      "Tuning": "You can open the tuning menu by clicking on the tuning button. From this "
      "menu you can do the following: \n\nAdd capo: Use the capo dropdown to change which fret"
      " the capo is on. Fret 0 counts as no capo.\n\nGuitar string count: Change the number of"
      " strings your guitar has; choose 6 for 6 string guitar, 7 for 7 string, etc.\n\nTuning:"
      " Using the dropdown, you can change what tuning you are using. This includes a custom"
      " tuning preset that you can customize. To do so, when outside of the tuning menu, click"
      " on the the tuning letters on the left and type in your desired notes. Your tuning will"
      " be saved under custom.\n\nTranspose: This will change your tuning to the desired tuning,"
      " while preserving the notes. This means that the frets will change, but the notes that "
      "would actually be played will stay the same. For instance, when going from E standard "
      "to Eb standard, the frets will go up by 1, but the notes themselves will stay the same.",
      "Chord Presets": "You can save custom chords and then place them wherever you like. \n\n"
      "Saving Chords: To do this, first select a cell on the line with your desired chord. Next"
      " click  \"Create Chord\". Type in the name of the chord, then click save. The chord will"
      " be saved under the insert chord dropdown. \n\nInsert Chord: Within the main toolbar, simply"
      " select your chord in the dropdown, then click insert, and the chord will be placed at your"
      " current selection.",
}
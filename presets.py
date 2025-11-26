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
      "undo_redo_icon": 35,
      "help_icon": 48,
      "symbol_button": 28,
      "canvas_frame_border": 3
}
colors = {
      "button_grey": "#878787",
      "dark_grey": "#595959",
      "select": "#87CEEB",
      "cell": "#585959"
}
padding = {
      "symbol_frame": 5,
      "symbol": 3,
      "canvas_frame": 5,
      "insert_chord": 10,
      "end_widget": 20,
      "undo_redo": 10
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

import tkinter as tk 
from typing import TYPE_CHECKING
import presets
from tkinter import ttk
from Modal import Modal

if TYPE_CHECKING:
    from TabController import TabController

class UserControls:
    def __init__(self, root, controller: 'TabController'):
        self.root = root
        self.controller = controller
        controlsPane = tk.Frame(root) 
        controlsPane.pack() 

        menubar = tk.Menu(root)
        self.root.config(menu=menubar)

        fileOptions = tk.Menu(menubar, tearoff=0)
        fileOptions.add_command(label="Save", command=controller.saveTab)
        fileOptions.add_command(label="Open", command=controller.loadTab)
        fileOptions.add_command(label="Export to txt", command=controller.exportTab)
        fileOptions.add_command(label="Export to pdf", command=controller.exportPDF)
        menubar.add_cascade(label="File", menu=fileOptions)

        editOptions = tk.Menu(menubar, tearoff=0) 
        editOptions.add_command(label="Undo          Ctrl+Z", command=controller.undo)
        editOptions.add_command(label="Redo          Ctrl+Y", command=controller.redo)
        editOptions.add_command(label="Copy          Ctrl+C", command=lambda:print("COPY PLACEHOLDER"))
        editOptions.add_command(label="Cut             Ctrl+X", command=lambda:print("CUT PLACEHOLDER"))
        editOptions.add_command(label="Paste          Ctrl+V", command=lambda:print("PASTE PLACEHOLDER"))
        editOptions.add_command(label="Deselect     Ctrl+D", command=controller.deselectCell)
        editOptions.add_command(label="Delete         Del", command=controller.deleteCell)

        menubar.add_cascade(label="Edit", menu=editOptions)


        self.tuning_modal = TuningModal(root, controller)
        self.new_chord_modal = NewChordModal(root, controller)

        chordFrame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=5,pady=5)
        chordFrame.grid(row=0, column=3)
        self.chordChoice = ttk.Combobox(chordFrame, values=list(presets.user_chords.keys()), state="readonly")
        self.chordChoice.pack(padx=20, pady=20)
        insertChord = tk.Button(chordFrame, text="Insert Chord", command=controller.insertChord)
        insertChord.pack() 



        # Add deselect button
        # deselect_button = tk.Button(controlsPane, text="Deselect", command=controller.deselectCell, 
        #                               bg="#ff6b6b", fg="white", 
        #                               font=("Helvetica", presets.ui_size["button_font_size"], "bold"))
        # deselect_button.grid(row=1, column=2)
        # Add delete button
        # delete_button = tk.Button(controlsPane, text="Delete", command=controller.deleteCell, 
        #                               bg="#ff6b6b", fg="white", 
        #                               font=("Helvetica", presets.ui_size["button_font_size"], "bold"))
        # delete_button.grid(row=1, column=1)
        
        # Add Undo and Redo buttons
        undoRedoFrame = tk.Frame(controlsPane)
        undoRedoFrame.grid(row=0, column=5)
        undo_button = tk.Button(undoRedoFrame, text="Undo", command=controller.undo, 
                                      bg="#ff6b6b", fg="white", 
                                      font=("Helvetica", presets.ui_size["button_font_size"], "bold"))
        undo_button.pack()
        redo_button = tk.Button(undoRedoFrame, text="Redo", command=controller.redo, 
                                      bg="#ff6b6b", fg="white", 
                                      font=("Helvetica", presets.ui_size["button_font_size"], "bold"))
        redo_button.pack()

        # Add symbol buttons
        symbol_frame = tk.Frame(controlsPane)
        symbol_frame.grid(row=0, column=6, columnspan=2)
        tk.Label(symbol_frame, text="Symbols:", font=("Helvetica", 10, "bold")).pack()
        
        for symbol, code in presets.symbols:
            btn = tk.Button(symbol_frame, text=symbol, command=lambda c=code: controller.insertSymbol(c),
                          bg="#4CAF50", fg="white", font=("Helvetica", presets.ui_size["symbol_font"]))
            btn.pack(side=tk.LEFT, padx=2)

        tk.Button(controlsPane, text="tuning",command=self.tuning_modal.show,
                  font=("Helvetica", presets.ui_size["button_font_size"], "bold")).grid(row=0, column=0)
        tk.Button(controlsPane, text="New Chord",command=self.new_chord_modal.show,
                  font=("Helvetica", presets.ui_size["button_font_size"], "bold")).grid(row=0, column=1)  

        
class TuningModal(Modal):
    def __init__(self, root, controller: 'TabController'):
        super().__init__(root, "Tuning") 
        tk.Button(self, text="Close", command=self.hide,
                  font=("Helvetica", presets.ui_size["button_font_size"], "bold")).grid(row=1, column=1)
        # Add tuning presets dropdown
        self.tuning_var = tk.StringVar(value="Standard")
        tuning_frame = tk.Frame(self, borderwidth=2, relief="sunken", )
        tuning_frame.grid(row=0, column=1)
        tk.Label(tuning_frame, text="Tuning:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        self.tuning_dropdown = tk.OptionMenu(tuning_frame, self.tuning_var, 
                                             *presets.tuning_presets[6].keys(), 
                                             command=controller.changeTuningPreset)
        self.tuning_dropdown.config(font=("Helvetica", 10))
        self.tuning_dropdown.pack(side=tk.LEFT)

         # Add dropdown for string count
        self.string_var = tk.StringVar(value="6")
        string_frame = tk.Frame(self, borderwidth=2, relief="sunken", padx=5,pady=5)
        string_frame.grid(row=1, column=0)
        tk.Label(string_frame, text="Guitar String Count", font=("Helvetica", 12, "bold")).pack()
        tk.Label(string_frame, text="Strings:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        string_dropdown = tk.OptionMenu(string_frame, self.string_var, 
                                        "6", "7", "8", 
                                        command=controller.changeStringCount)
        string_dropdown.config(font=("Helvetica", 10))
        string_dropdown.pack(side=tk.LEFT)

        self.transpose_var = tk.StringVar(value="Standard")
        transposeFrame = tk.Frame(self, borderwidth=2, relief="sunken", padx=5,pady=5)
        transposeFrame.grid(row=0, column=2)
        tk.Label(transposeFrame, text="Transpose", font=("Helvetica", 12, "bold")).pack()
        self.transposeChoice = tk.OptionMenu(transposeFrame, self.transpose_var, *presets.tuning_presets[6].keys())
        self.transposeChoice.pack() 
        transposeButton = tk.Button(transposeFrame, text="transpose", 
                                    command=controller.transposeTab)
        transposeButton.pack()

        # Add Capo panel - positioned on the right
        self.capo_var = tk.StringVar(value="0")
        capo_frame = tk.Frame(self, borderwidth=2, relief="sunken", padx=10, pady=5)
        capo_frame.grid(row=0, column=0) 
        tk.Label(capo_frame, text="Capo", font=("Helvetica", 12, "bold")).pack()
        capo_selector_frame = tk.Frame(capo_frame)
        capo_selector_frame.pack()
        tk.Label(capo_selector_frame, text="Capo Fret:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        capo_options = ["0"] + [str(i) for i in range(1, 13)]  # 0-12 frets
        capo_dropdown = tk.OptionMenu(capo_selector_frame, self.capo_var, 
                                      *capo_options, command=controller.changeCapo)
        capo_dropdown.config(font=("Helvetica", 10))
        capo_dropdown.pack(side=tk.LEFT)

class NewChordModal(Modal):
    def __init__(self, root, controller: 'TabController'):
        super().__init__(root, "Create New Chord") 
        tk.Button(self, text="Close", command=self.hide,
                  font=("Cancel", presets.ui_size["button_font_size"], "bold")).grid(row=1, column=1)
        chordFrame = tk.Frame(self, borderwidth=2, relief="sunken", padx=5,pady=5)
        chordFrame.grid(row=0, column=3)
        self.chordName = tk.Entry(chordFrame)
        self.chordName.pack() 
        saveChord = tk.Button(chordFrame, text="Save Current Chord", command=controller.saveChord)
        saveChord.pack()


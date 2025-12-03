import tkinter as tk 
from typing import TYPE_CHECKING
import presets
from tkinter import ttk
from Modal import Modal
from PIL import Image, ImageTk
from tkinter import messagebox
from paths import resource_path

if TYPE_CHECKING:
    from TabController import TabController

class UserControls:
    """Handles most of the widgets for the software, including some modal windows."""
    def __init__(self, root, controller: 'TabController'):

        # shorthands
        colors = presets.colors  
        ui_size = presets.ui_size
        padding = presets.padding

        self.root = root
        self.controller = controller
        controlsPane = tk.Frame(root) 
        controlsPane.pack(fill="x", pady=padding["control_pane_y"]) 

        
        for i in range(2,7):
            controlsPane.grid_columnconfigure(i, weight=1)
        controlsPane.grid_columnconfigure(0, weight=0)
        controlsPane.grid_columnconfigure(8, weight=0)
        controlsPane.grid_columnconfigure(1, weight=5)
        controlsPane.grid_columnconfigure(7, weight=5)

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
        editOptions.add_command(label="Copy          Ctrl+C", command=controller.copy)
        editOptions.add_command(label="Cut             Ctrl+X", command=controller.cut)
        editOptions.add_command(label="Paste          Ctrl+V", command=controller.paste)
        editOptions.add_command(label="Deselect     Ctrl+D", command=controller.deselectCell)
        editOptions.add_command(label="Delete         Del", command=controller.deleteCell)

        menubar.add_cascade(label="Edit", menu=editOptions)

        self.tuning_modal = TuningModal(root, controller)
        self.new_chord_modal = NewChordModal(root, controller)
        self.help_modal = HelpModal(root, controller)

        chordFrame = tk.Frame(controlsPane, borderwidth=2, relief="raised", padx=5,pady=5, bg=colors["dark_grey"])
        chordFrame.grid(row=0, column=5)
        self.chordChoice = ttk.Combobox(chordFrame, values=list(presets.user_chords.keys()), 
                                        state="readonly", width=ui_size["chord_selection"])
        self.chordChoice.grid(row=0, column=1)
        self.chordChoice.config(font=("Helvetica", ui_size["small_font"]))
        insertChord = tk.Button(chordFrame, text="Insert Chord", command=controller.insertChord,
                                bg=colors["button_grey"], fg="white", 
                                font=("Helvetica", ui_size["button_font_size"], "bold"))
        insertChord.grid(row=0, column=0, padx=padding["insert_chord"])
        
        # Add undo and redo buttons
        # we have to scale icons to resolution 
        undoRedoFrame = tk.Frame(controlsPane, bg=colors["dark_grey"])
        undoRedoFrame.grid(row=0, column=8, padx=(0,padding["end_widget"]))
        try:
            undoImg = Image.open(resource_path("images/undo.png"))
            redoImg = Image.open(resource_path("images/redo.png"))
            target_size = ui_size["undo_redo_icon"]
            undoImg = undoImg.resize((target_size, target_size), Image.LANCZOS)
            redoImg = redoImg.resize((target_size, target_size), Image.LANCZOS)
            undoIcon = ImageTk.PhotoImage(undoImg)
            redoIcon = ImageTk.PhotoImage(redoImg)
            undo_button = tk.Button(undoRedoFrame, image=undoIcon, command=controller.undo, bg=colors["button_grey"])
        
            redo_button = tk.Button(undoRedoFrame, image=redoIcon, command=controller.redo, bg=colors["button_grey"])
            undo_button.image = undoIcon
            redo_button.image = redoIcon
        except: # backup in case the images don't load 
            undo_button = tk.Button(undoRedoFrame, text="Undo", command=controller.undo, 
                                      bg=colors["button_grey"], fg="white", 
                                      font=("Helvetica", ui_size["button_font_size"], "bold"))
        
            redo_button = tk.Button(undoRedoFrame, text="Redo", command=controller.redo, 
                                      bg=colors["button_grey"], fg="white", 
                                      font=("Helvetica", ui_size["button_font_size"], "bold"))
        undo_button.grid(row=0, column=0, padx=(0,padding["undo_redo"]))
        redo_button.grid(row=0, column=2)

        # Add symbol buttons
        symbol_frame = tk.Frame(controlsPane, bg=colors["dark_grey"], padx=padding["symbol_frame"], 
                                pady=padding["symbol_frame"])
        symbol_frame.grid(row=0, column=6)
        tk.Label(symbol_frame, text="Symbols:", font=("Helvetica", ui_size["button_font_size"], "bold"), 
                 fg="white", bg=colors["dark_grey"]).pack()
        for symbol, code in presets.symbols:
            btn = tk.Button(symbol_frame, text=symbol, command=lambda c=code: controller.insertSymbol(c),
                          bg=colors["button_grey"], fg="white", padx=padding["symbol"], font=("Helvetica", ui_size["symbol_font"]))
            btn.pack(side=tk.LEFT, padx=2)

        tk.Button(controlsPane, text="Tuning",command=self.tuning_modal.show,
                  font=("Helvetica", ui_size["button_font_size"], "bold"),
                  fg="white", bg=colors["button_grey"]).grid(row=0, column=3)
        tk.Button(controlsPane, text="Create Chord",command=self.newChordCheck,
                  font=("Helvetica", ui_size["button_font_size"], "bold"),
                  fg="white", bg=colors["button_grey"]).grid(row=0, column=4) 

        try:
            helpImg = Image.open(resource_path("images/help.png"))
            target_size = ui_size["help_icon"]
            helpImg = helpImg.resize((target_size, target_size), Image.LANCZOS)
            helpIcon = ImageTk.PhotoImage(helpImg)
            help_button = tk.Button(controlsPane, command=self.help_modal.show,
                                    image=helpIcon, bg=colors["button_grey"])
            help_button.image = helpIcon
        except: # backup in case the image doesn't load 
            help_button = tk.Button(controlsPane, text="?",command=self.help_modal.show,
                  font=("Helvetica", ui_size["button_font_size"], "bold"),
                  fg="white", bg=colors["button_grey"])
        help_button.grid(row=0, column=0, padx=(padding["end_widget"],0))  
        
    def newChordCheck(self):
        if len(self.controller.tab.getCurrCoords()) != 1:
            messagebox.showwarning("Error", "Select a single cell before saving a chord.")
            return
        chord = self.controller.tab.giveCurrentChord() 
        if not chord:
            messagebox.showwarning("Error", "No chord was selected. Make sure a cell is selected on a line with a chord.")
            return
        self.new_chord_modal.show()
        
class TuningModal(Modal):
    """Modal that contains the widgets related to tuning:
    string count, tuning, transposing, capo"""
    def __init__(self, root, controller: 'TabController'):
        super().__init__(root, "Tuning") 

        ui_size = presets.ui_size
        padding = presets.padding

        self.grid_columnconfigure(0, weight=1, uniform="equal_cols")
        self.grid_columnconfigure(1, weight=1, uniform="equal_cols")
        
        self.grid_rowconfigure(0, weight=1, uniform="equal_rows")
        self.grid_rowconfigure(1, weight=1, uniform="equal_rows")

        tk.Button(self, text="Close", command=self.hide,
                  font=("Helvetica", ui_size["button_font_size"], "bold")).grid(row=2, 
                                                                                column=0,
                                                                                columnspan=2, 
                                                                                padx=padding["button"], 
                                                                                pady=padding["button"])
        # Add tuning presets dropdown
        self.tuning_var = tk.StringVar(value="Standard")
        tuning_frame = tk.Frame(self, borderwidth=2, relief="raised", 
                                padx=padding["tuning_widget"], pady=padding["tuning_widget"])
        tuning_frame.grid(row=0, column=1, sticky="nsew")
        tk.Label(tuning_frame, text="Tuning",  font=("Helvetica", ui_size["button_font_size"])).pack(padx=5)
        self.tuning_dropdown = tk.OptionMenu(tuning_frame, self.tuning_var, 
                                             *presets.tuning_presets[6].keys(), 
                                             command=controller.changeTuningPreset)
        self.tuning_dropdown.config(font=("Helvetica", ui_size["small_font"]))
        self.tuning_dropdown.pack()

         # Add dropdown for string count
        self.string_var = tk.StringVar(value="6")
        string_frame = tk.Frame(self, borderwidth=2, relief="raised", 
                                padx=padding["tuning_widget"], pady=padding["tuning_widget"])
        string_frame.grid(row=1, column=0, sticky="nsew")
        tk.Label(string_frame, text="Guitar String Count", 
                 font=("Helvetica", ui_size["button_font_size"], "bold")).pack()
        tk.Label(string_frame, text="Strings:", font=("Helvetica", ui_size["small_font"])).pack(side=tk.LEFT, padx=5)
        string_dropdown = tk.OptionMenu(string_frame, self.string_var, 
                                        "6", "7", "8", 
                                        command=controller.changeStringCount)
        string_dropdown.config(font=("Helvetica", ui_size["small_font"]))
        string_dropdown.pack(side=tk.LEFT)

        self.transpose_var = tk.StringVar(value="Standard")
        transposeFrame = tk.Frame(self, borderwidth=2, relief="raised", 
                                  padx=padding["tuning_widget"], pady=padding["tuning_widget"])
        transposeFrame.grid(row=1, column=1, sticky="nsew")
        tk.Label(transposeFrame, text="Transpose", font=("Helvetica", ui_size["button_font_size"], "bold")).pack()
        self.transposeChoice = tk.OptionMenu(transposeFrame, self.transpose_var, *presets.tuning_presets[6].keys())
        self.transposeChoice.pack() 
        self.transposeChoice.config(font=("Helvetica", ui_size["small_font"]))
        transposeButton = tk.Button(transposeFrame, text="transpose", 
                                    command=controller.transposeTab,
                                    font=("Helvetica", ui_size["small_font"], "bold"))
        transposeButton.pack()

        # Add Capo panel - positioned on the right
        self.capo_var = tk.StringVar(value="0")
        capo_frame = tk.Frame(self, borderwidth=2, relief="raised", padx=padding["tuning_widget"],
                               pady=padding["tuning_widget"])
        capo_frame.grid(row=0, column=0, sticky="nsew") 
        tk.Label(capo_frame, text="Capo", font=("Helvetica", ui_size["button_font_size"], "bold")).pack()
        capo_selector_frame = tk.Frame(capo_frame)
        capo_selector_frame.pack()
        tk.Label(capo_selector_frame, text="Capo Fret:", font=("Helvetica", ui_size["small_font"])).pack(side=tk.LEFT, padx=5)
        capo_options = ["0"] + [str(i) for i in range(1, 13)]  # 0-12 frets
        capo_dropdown = tk.OptionMenu(capo_selector_frame, self.capo_var, 
                                      *capo_options, command=controller.changeCapo)
        capo_dropdown.config(font=("Helvetica", ui_size["small_font"]))
        capo_dropdown.pack(side=tk.LEFT)

class NewChordModal(Modal):
    """Modal that allows the user to name a new chord"""
    def __init__(self, root, controller: 'TabController'):
        super().__init__(root, "Create New Chord") 
        padding = presets.padding
        chordFrame = tk.Frame(self, borderwidth=2, relief="raised", 
                              padx=padding["chord_frame"],pady=padding["chord_frame"])
        chordFrame.pack()
        tk.Label(chordFrame, text="Choose Chord Name", 
                             font=("Helvetica", presets.ui_size["button_font_size"], "bold")).pack()
        self.chordName = tk.Entry(chordFrame, font=("Helvetica", presets.ui_size["button_font_size"]))
        self.chordName.pack(pady=padding["chord_spacing"]) 
        saveChord = tk.Button(chordFrame, text="Save Current Chord", command=controller.saveChord,
                              font=("Helvetica", presets.ui_size["button_font_size"], "bold"),
                              fg="white", bg=presets.colors["button_grey"])
        saveChord.pack()
class HelpModal(Modal):
    """Modal that shows the user information about each aspect of the software."""
    def __init__(self, root, controller: 'TabController'):
        super().__init__(root, "Help") 
        self.topics = tk.Listbox(self, font=("Helvetica", presets.ui_size["help_font"]),
                                 exportselection=False)
        for key in presets.help_subjects.keys():
            self.topics.insert(tk.END, key)
        self.topics.grid(row=0, column=0)
        self.help_info = tk.Text(self, wrap="word", font=("Helvetica", presets.ui_size["help_font"]),
                                 width=presets.ui_size["help_char_num"], state="disabled")
        self.help_info.grid(row=0, column=1)
        self.topics.bind("<<ListboxSelect>>", self.topicSelect)
        self.topics.selection_set(0)
        self.topics.activate(0)
        self.topicSelect(None)
    def topicSelect(self, event):
        
        current_subject = self.topics.get(self.topics.curselection()[0])
        self.help_info.config(state="normal")
        self.help_info.delete("1.0", "end")
        self.help_info.insert("1.0", presets.help_subjects[current_subject])
        self.help_info.config(state="disabled")


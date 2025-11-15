import tkinter as tk 
from typing import TYPE_CHECKING
import presets
from tkinter import ttk

if TYPE_CHECKING:
    from TabController import TabController

class UserControls:
    def __init__(self, root, controller: 'TabController'):
        controlsPane = tk.Frame(root) 
        controlsPane.pack() 

        # Add dropdown for string count
        string_frame = tk.Frame(controlsPane)
        string_frame.grid(row=1, column=0)
        tk.Label(string_frame, text="Strings:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        self.string_var = tk.StringVar(value="6")
        string_dropdown = tk.OptionMenu(string_frame, self.string_var, "6", "7", "8", command=controller.changeStringCount)
        string_dropdown.config(font=("Helvetica", 10))
        string_dropdown.pack(side=tk.LEFT)
        
        # Add tuning presets dropdown
        tuning_frame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", )
        tuning_frame.grid(row=0, column=1)
        tk.Label(tuning_frame, text="Tuning:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        self.tuning_var = tk.StringVar(value="Standard")
        self.tuning_dropdown = tk.OptionMenu(tuning_frame, self.tuning_var, *presets.tuning_presets[6].keys(), command=controller.changeTuningPreset)
        self.tuning_dropdown.config(font=("Helvetica", 10))
        self.tuning_dropdown.pack(side=tk.LEFT)
        
        transposeFrame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=5,pady=5)
        transposeFrame.grid(row=0, column=2)
        self.transpose_var = tk.StringVar(value="Standard")
        self.transposeChoice = tk.OptionMenu(transposeFrame, self.transpose_var, *presets.tuning_presets[6].keys())
        self.transposeChoice.pack() 
        transposeButton = tk.Button(transposeFrame, text="transpose", command=controller.transposeTab)
        transposeButton.pack()

        chordFrame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=5,pady=5)
        chordFrame.grid(row=0, column=3)
        self.chordChoice = ttk.Combobox(chordFrame, values=list(presets.user_chords.keys()), state="readonly")
        self.chordChoice.pack(padx=20, pady=20)
        self.chordName = tk.Entry(chordFrame)
        self.chordName.pack() 
        saveChord = tk.Button(chordFrame, text="Save Current Chord", command=controller.saveChord)
        saveChord.pack()
        insertChord = tk.Button(chordFrame, text="Insert Chord", command=controller.insertChord)
        insertChord.pack() 

        # Add deselect button
        deselect_button = tk.Button(controlsPane, text="Deselect", command=controller.deselectCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        deselect_button.grid(row=1, column=2)
        # Add delete button
        delete_button = tk.Button(controlsPane, text="Delete", command=controller.deleteCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        delete_button.grid(row=1, column=1)
        
        # Add Undo and Redo buttons
        undoRedoFrame = tk.Frame(controlsPane)
        undoRedoFrame.grid(row=0, column=5)
        undo_button = tk.Button(undoRedoFrame, text="Undo", command=controller.undo, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        undo_button.pack()
        redo_button = tk.Button(undoRedoFrame, text="Redo", command=controller.redo, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        redo_button.pack()

        # Add export button
        export_button = tk.Button(controlsPane, text="Export", command=controller.exportTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        export_button.grid(row=0, column=6)

        # Add export to PDF button
        export_buttonPDF = tk.Button(controlsPane, text="Export to PDF", command=controller.exportPDF, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        export_buttonPDF.grid(row=1, column=6)

        

        #Add save Tab button
        save_button = tk.Button(controlsPane, text="Save", command=controller.saveTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        save_button.grid(row=2, column=6)

        #Add load Tab button
        load_button = tk.Button(controlsPane, text="Load", command=controller.loadTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        load_button.grid(row=2, column=7)
        
        # Add symbol buttons
        symbol_frame = tk.Frame(controlsPane)
        symbol_frame.grid(row=2, column=0, columnspan=4)
        tk.Label(symbol_frame, text="Symbols:", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        
        
        for label, symbol, code in presets.symbols:
            btn = tk.Button(symbol_frame, text=label, command=lambda c=code: controller.insertSymbol(c),
                          bg="#4CAF50", fg="white", font=("Helvetica", 9))
            btn.pack(side=tk.LEFT, padx=2)
        
        # Add Capo panel - positioned on the right
        capo_frame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=10, pady=5)
        capo_frame.grid(row=0, column=0) 
        tk.Label(capo_frame, text="Capo", font=("Helvetica", 12, "bold")).pack()
        
        capo_selector_frame = tk.Frame(capo_frame)
        capo_selector_frame.pack()
        tk.Label(capo_selector_frame, text="Capo Fret:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        
        self.capo_var = tk.StringVar(value="0")
        capo_options = ["0"] + [str(i) for i in range(1, 13)]  # 0-12 frets
        capo_dropdown = tk.OptionMenu(capo_selector_frame, self.capo_var, *capo_options, command=controller.changeCapo)
        capo_dropdown.config(font=("Helvetica", 10))
        capo_dropdown.pack(side=tk.LEFT)

import tkinter as tk
from tkinter import filedialog, messagebox
from GuitarTab import GuitarTab
from tkinter import messagebox
import math
from tkinter import ttk

class GUI:
    
    def __init__(self):
        root = tk.Tk()
        self.tab = GuitarTab()
        self.selected_cell = None  # Track the currently selected cell
        self.selected_tuning = None  # Track the currently selected tuning label
        canvasFrame = tk.Frame(root)
        canvasFrame.pack()
        self.canvas = tk.Canvas(canvasFrame, width=950, height=500, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        controlsPane = tk.Frame(root) 
        controlsPane.pack() 
        
        scrollbar = tk.Scrollbar(canvasFrame)
        scrollbar.config(command=self.canvas.yview)
        self.canvas.config(yscrollcommand=scrollbar.set)
        root.unbind_class("Scrollbar", "<MouseWheel>")
        for widget in (self.canvas, scrollbar):
            widget.bind("<Enter>", lambda e: root.bind("<MouseWheel>", lambda event: self.canvas.yview_scroll(-int(event.delta / 120), "units")))
            widget.bind("<Leave>", lambda e: root.unbind("<MouseWheel>") )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        #Add undo/redo stacks
        self.stackUndo = []
        self.stackRedo = []
        
        # Add dropdown for string count
        string_frame = tk.Frame(controlsPane)
        string_frame.grid(row=0, column=0)
        tk.Label(string_frame, text="Strings:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        self.string_var = tk.StringVar(value="6")
        string_dropdown = tk.OptionMenu(string_frame, self.string_var, "6", "7", "8", command=self.changeStringCount)
        string_dropdown.config(font=("Helvetica", 10))
        string_dropdown.pack(side=tk.LEFT)
        
        # Add tuning presets dropdown
        tuning_frame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", )
        tuning_frame.grid(row=0, column=1)
        tk.Label(tuning_frame, text="Tuning:", font=("Helvetica", 10)).pack(side=tk.LEFT, padx=5)
        self.tuning_var = tk.StringVar(value="Standard")
        self.tuning_presets = {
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
        self.user_chords = {} # user defines these chords, so it will start blank 
        

        self.tuning_dropdown = tk.OptionMenu(tuning_frame, self.tuning_var, *self.tuning_presets[6].keys(), command=self.changeTuningPreset)
        self.tuning_dropdown.config(font=("Helvetica", 10))
        self.tuning_dropdown.pack(side=tk.LEFT)
        
        self.notesReference = ("A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#")

        transposeFrame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=5,pady=5)
        transposeFrame.grid(row=0, column=2)
        self.transpose_var = tk.StringVar(value="Standard")
        self.transposeChoice = tk.OptionMenu(transposeFrame, self.transpose_var, *self.tuning_presets[6].keys())
        self.transposeChoice.pack() 
        self.transposeButton = tk.Button(transposeFrame, text="transpose", command=self.transposeTab)
        self.transposeButton.pack()

        chordFrame = tk.Frame(controlsPane, borderwidth=2, relief="sunken", padx=5,pady=5)
        chordFrame.grid(row=0, column=3)
        self.chordChoice = ttk.Combobox(chordFrame, values=list(self.user_chords.keys()), state="readonly")
        self.chordChoice.pack(padx=20, pady=20)
        self.chordName = tk.Entry(chordFrame)
        self.chordName.pack() 
        saveChord = tk.Button(chordFrame, text="Save Current Chord", command=self.saveChord)
        saveChord.pack()
        insertChord = tk.Button(chordFrame, text="Insert Chord", command=self.insertChord)
        insertChord.pack() 

        # Add deselect button
        deselect_button = tk.Button(controlsPane, text="Deselect", command=self.deselectCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        deselect_button.grid(row=0, column=0)
        # Add delete button
        delete_button = tk.Button(controlsPane, text="Delete", command=self.deleteCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        delete_button.grid(row=0, column=0)
        
        # Add Undo and Redo buttons
        undoRedoFrame = tk.Frame(controlsPane)
        undoRedoFrame.grid(row=0, column=5)
        undo_button = tk.Button(undoRedoFrame, text="Undo", command=self.undo, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        undo_button.pack()
        redo_button = tk.Button(undoRedoFrame, text="Redo", command=self.redo, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        redo_button.pack()

        # Add export button
        export_button = tk.Button(controlsPane, text="Export", command=self.exportTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        
        export_button.grid(row=0, column=6)

        #Add save Tab button
        save_button = tk.Button(controlsPane, text="Save", command=self.saveTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        save_button.grid(row=1, column=6)

        #Add load Tab button
        load_button = tk.Button(controlsPane, text="Load", command=self.loadTab, 
                                      bg="#d3d3d3", fg="black", font=("Helvetica", 12, "bold"))
        load_button.grid(row=1, column=7)
        
        # Add symbol buttons
        symbol_frame = tk.Frame(controlsPane)
        symbol_frame.grid(row=1, column=0, columnspan=4)
        tk.Label(symbol_frame, text="Symbols:", font=("Helvetica", 10, "bold")).pack(side=tk.LEFT, padx=5)
        
        symbols = [
            ("Bend (b)", "b", 100),
            ("Hammer (h)", "h", 101),
            ("Pull-off (p)", "p", 102),
            ("Slide Up (/)", "/", 103),
            ("Slide Down (\\)", "\\", 104),
            ("Vibrato (~)", "~", 105)
        ]
        
        for label, symbol, code in symbols:
            btn = tk.Button(symbol_frame, text=label, command=lambda c=code: self.insertSymbol(c),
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
        capo_dropdown = tk.OptionMenu(capo_selector_frame, self.capo_var, *capo_options, command=self.changeCapo)
        capo_dropdown.config(font=("Helvetica", 10))
        capo_dropdown.pack(side=tk.LEFT)
        # save_button = self.canvas.create_rectangle(50, 50, 150, 100, fill="#3c8ed6", outline="", tags="button1")
        # self.canvas.create_text(100, 75, text="Save", fill="red", font=("Helvetica", 12, "bold"), tags="button1")
        # self.canvas.tag_bind("button1", "<Button-1>", lambda event: self.on_button_click(event, "Cancel"))
        # self.canvas.tag_bind("button1", "<Enter>", self.on_button_enter)
        # self.canvas.tag_bind("button1", "<Leave>", self.on_button_leave)
        #self.tab.doubleLength()

        # this part is for testing purposes (you are free to delete if no longer necessary)
        self.tab.curr = [5, 3]
        self.tab.addNote(3)
        self.tab.curr = [4,3]
        self.tab.addNote(5)
        self.tab.curr = [3,3]
        self.tab.addNote(5)
        root.bind("<Key>", self.keyPressed)
        root.bind("<Button-1>", lambda e: e.widget.focus_set()) 
        self.renderTab()
        root.mainloop()

    def changeCapo(self, value):
        """Change the capo position"""
        self.updateStack()
        self.tab.capo = int(value)
        self.renderTab()
        print(f"Capo set to fret {value}")

    def changeTuningPreset(self, preset_name):
        """Change tuning based on preset selection"""
        current_presets = self.tuning_presets[self.tab.strings]
        self.selected_tuning = None
        if preset_name in current_presets:
            # .copy() so that we are not using a reference. using a reference would mean that when we edit it, it will edit the presets 
            tuning = current_presets[preset_name].copy() 
            if len(tuning) == self.tab.strings:
                self.updateStack()
                self.tab.setTuning(tuning)
                self.renderTab()
    
    def updateTuningDropdown(self):
        """Update the tuning dropdown options based on current string count"""
        # Get the menu from the OptionMenu
        tuningMenu = self.tuning_dropdown["menu"]
        tuningMenu.delete(0, "end")
        transposeMenu = self.transposeChoice["menu"]
        transposeMenu.delete(0, "end")
        
        # Add new options based on current string count
        current_presets = self.tuning_presets[self.tab.strings]
        for preset in current_presets.keys():
            tuningMenu.add_command(label=preset, command=lambda value=preset: self.tuning_var.set(value) or self.changeTuningPreset(value))
            transposeMenu.add_command(label=preset, command=lambda value=preset: self.transpose_var.set(value))

    def tuningLabelClick(self, event):
        """Handle click on tuning label to select it for editing"""
        tags = self.returnTags(event)
        if len(tags) > 0 and tags[0] == "tuning":
            string_index = int(tags[1])
            
            # Deselect previous tuning label if there is one
            if self.selected_tuning is not None:
                self.canvas.itemconfig(f"tuning&&{self.selected_tuning}", fill="blue")
            
            # Deselect any selected cell
            if self.selected_cell is not None:
                prev_cell = f"{self.selected_cell[0]}-{self.selected_cell[1]}"
                self.canvas.itemconfig(f"background&&{prev_cell}", fill="#585959")
                self.selected_cell = None
            
            # Select the tuning label
            self.selected_tuning = string_index
            self.canvas.itemconfig(f"tuning&&{string_index}", fill="red")

    def changeStringCount(self, value):
        """Change the number of strings in the tab"""
        self.updateStack()
        new_string_count = int(value)
        self.tab.strings = new_string_count
        import numpy as np
        old_data = self.tab.data
        self.tab.data = np.zeros((new_string_count, self.tab.length)) - 1
        # Copy over existing data up to the minimum of old and new string counts
        copy_strings = min(old_data.shape[0], new_string_count)
        self.tab.data[:copy_strings, :] = old_data[:copy_strings, :]
        
        # Set default tuning for the new string count
        current_presets = self.tuning_presets[new_string_count]
        first_preset = list(current_presets.keys())[0]  # Get first preset 
        self.tab.tuning = current_presets[first_preset]
        self.tuning_var.set(first_preset)
        self.transpose_var.set(first_preset)
        
        # Update tuning dropdown options
        self.updateTuningDropdown()
        self.selected_tuning = None
        self.selected_cell = None
        self.renderTab()

    def returnTags(self, event):
        id = event.widget.find_withtag("current")
        return event.widget.gettags(id)
    
    def cellClick(self, event):
        stringIndex, lineIndex = map(int, self.returnTags(event)[2].split("-")) # map(int) makes them all ints instead of strings
        #print("CELL INDEX:", stringIndex, lineIndex)
        
        # Deselect previous cell if there is one
        if self.selected_cell is not None:
            prev_cell = f"{self.selected_cell[0]}-{self.selected_cell[1]}"
            self.canvas.itemconfig(f"background&&{prev_cell}", fill="#585959")
        
        # Select the new cell
        cellIndex = self.returnTags(event)[2]
        self.selected_cell = (stringIndex, lineIndex)
        self.tab.curr = [stringIndex, lineIndex]
        self.canvas.itemconfig(f"background&&{cellIndex}", fill="#87CEEB")  # Light blue color 
    def cellHoverEnter(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color if this cell is not selected
        if self.selected_cell != (stringIndex, lineIndex):
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#808181") # change the background, not the text 
    
    def cellHoverLeave(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color back if this cell is not selected
        if self.selected_cell != (stringIndex, lineIndex):
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#585959") # change the background, not the text
    
    def keyPressed(self, event): 
        if isinstance(event.widget, tk.Entry): # prevent from typing in entry and typing number in cell at the same time 
            return 
        if self.selected_tuning is not None: # if tuning label is selected 
            # Handle typing for tuning labels
            char = event.char
            if char.isalpha() or char == '#':
                current_tuning = self.tab.getTuning(self.selected_tuning)
                # Allow building up tuning string (e.g., "C" then "#" for "C#")
                if len(current_tuning) < 3:  # Limit to reasonable length
                    self.updateStack()
                    new_tuning = current_tuning + char.upper()
                    self.tab.tuning[-(self.selected_tuning + 1)] = new_tuning
                    self.tuning_var.set("Custom")
                    self.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                    self.renderTab()
            elif event.keysym == "BackSpace":
                current_tuning = self.tab.getTuning(self.selected_tuning)
                if len(current_tuning) > 0:
                    self.updateStack()
                    new_tuning = current_tuning[:-1]
                    self.tab.tuning[-(self.selected_tuning + 1)] = new_tuning
                    self.tuning_var.set("Custom")
                    self.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                    self.renderTab()
            elif event.keysym == "Delete":
                self.updateStack()
                self.tab.tuning[-(self.selected_tuning + 1)] = ""
                self.tuning_var.set("Custom")
                self.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                self.renderTab()
            
        elif self.selected_cell is not None:
            # Handle typing for cells
            numPressed = event.char
            
            # Check for symbol shortcuts
            symbol_map = {
                'b': 100,  # bend
                'h': 101,  # hammer-on
                'p': 102,  # pull-off
                '/': 103,  # slide up
                '\\': 104, # slide down
                '~': 105   # vibrato
            }
            
            if numPressed in symbol_map:
                self.insertSymbol(symbol_map[numPressed])
            elif numPressed.isdigit():
                self.insertNumber(numPressed)
            elif event.keysym == "Delete":
                self.deleteCell()
        
    def deselectCell(self):
        """Deselect the currently selected cell or tuning label"""
        if self.selected_cell is not None:
            cellIndex = f"{self.selected_cell[0]}-{self.selected_cell[1]}"
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#585959")
            self.selected_cell = None
            print("Cell deselected")
        if self.selected_tuning is not None:
            self.canvas.itemconfig(f"tuning&&{self.selected_tuning}", fill="blue")
            self.selected_tuning = None
            print("Tuning label deselected") 
    
    def insertSymbol(self, symbol_code):
        """Insert a symbol into the currently selected cell"""
        if self.selected_cell is None:
            return
        
        self.updateStack()
        string, line = self.selected_cell
        self.tab.addNote(symbol_code)
        self.renderTab()
    
    def insertNumber(self, keyPressed):
        #If no cell is selected, return.
        if self.selected_cell is None:
            return
        
        #If the input isn't a digit, return.
        
        #Stops the function if the number in selected cell is greater than 99.
        string, line = self.selected_cell
        note = self.tab.getNote(string, line)
        if note != -1 and note > 9:
            return
        
        if note == -1:
            newNum = int(keyPressed)
        else:
            newNum = int(f"{note}{keyPressed}")
        
        #If the number we're adding to selected cell is more than 2 digits, return.
        if newNum > 99:
            return
        
        self.updateStack()
        #Add new number to the data structure and re-render the tab.
        # self.tab.curr = [string, line]
        self.tab.addNote(newNum)
        self.renderTab()
        
    def deleteCell(self):
        """Deletes content of current cell"""
        if self.selected_cell is not None:
            self.updateStack()
            self.tab.removeCurrNote()
            self.renderTab()
            print("Content deleted")
    
    def undo(self):
        """Undoes previous input"""
        if (bool(self.stackUndo)):
            self.stackRedo.append(self.tab.createCopy())
            self.tab = self.stackUndo.pop()
            self.selected_cell = None
            self.renderTab()
            print("undo")
    
    def redo(self):
        """Redoes last undo"""
        if (bool(self.stackRedo)):
            self.stackUndo.append(self.tab.createCopy())
            self.tab = self.stackRedo.pop()
            self.selected_cell = None
            self.renderTab()
            print("redo")
    
    def updateStack(self): 
        """Resets redo stack and adds to undo stack. Storing the whole array is technically inefficient,
        however for this use case it does not really matter. GUI redraws likely will take longer than copying
        the tab object in any reasonable scenario. Additionally the amount of storage this stack will take on
        RAM is negligible."""
        self.stackRedo = []
        
        # prevent undo stack from getting unreasonably large  this shouldn't really be a big problem, but it's best 
        # to put this here to avoid any possible issues even if unlikely
        if len(self.stackUndo) >= 200:
            self.stackUndo.pop(0)

        self.stackUndo.append(self.tab.createCopy())

    def saveTab(self):
        """save the guitar tab to a csv file"""
        try:
            # Open file dialog to choose save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("Comma Seperated Values", "*.csv"), ("All files", "*.*")],
                title="Save Guitar Tab"
            )
            
            # If user didn't cancel the dialog
            if filename:
                self.tab.saveCSV(filename)
                messagebox.showinfo("Save Successful", f"Tab saved to:\n{filename}")
                print(f"Tab saved to: {filename}")
        except Exception as e:
            messagebox.showerror("Save Failed", f"Failed to save tab:\n{str(e)}")
            print(f"Export error: {e}")

    def loadTab(self):
        """load the guitar tab from a csv file"""
        try:
            # Open file dialog to choose save location
            filename = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("Comma Separated Values", "*.csv"), ("All files", "*.*")],
            title="Open Guitar Tab"
        )
            
            # If user didn't cancel the dialog
            if filename:
                self.tab.loadCSV(filename)
                self.renderTab() 
                messagebox.showinfo("Load Successful", f"Tab loaded from:\n{filename}")
                print(f"Tab loaded from: {filename}")
        except Exception as e:
            messagebox.showerror("Load Failed", f"Failed to load tab:\n{str(e)}")
            print(f"Export error: {e}")        

    def exportTab(self):
        """Export the guitar tab to a text file"""
        try:
            # Open file dialog to choose save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Export Guitar Tab"
            )
            
            # If user didn't cancel the dialog
            if filename:
                self.tab.exportToASCII(filename)
                messagebox.showinfo("Export Successful", f"Tab exported to:\n{filename}")
                print(f"Tab exported to: {filename}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Failed to export tab:\n{str(e)}")
            print(f"Export error: {e}")

    def findTransposeDistance(self, srcNote, targetNote):
        srcIndex = self.notesReference.index(srcNote)
        targetIndex = self.notesReference.index(targetNote)
        distance = (targetIndex - srcIndex) % 12 
        if distance > 6: # would be transposing wrong way 
            distance -= 12 
        return distance
    
    def transposeTab(self):
        for i in range(self.tab.strings):
            srcTuning = self.tab.tuning 
            targetTuning = self.tuning_presets[self.tab.strings][self.transpose_var.get()] 
            currSrcNote = srcTuning[-(i + 1)]
            currTargetNote = targetTuning[-(i + 1)]
            transposeDistance = self.findTransposeDistance(currSrcNote, currTargetNote)
            self.tab.transposeString(i, transposeDistance)
        self.tuning_var.set(self.transpose_var.get())
        self.changeTuningPreset(self.transpose_var.get()) # this will also re-render 
    def saveChord(self):
        if self.chordName.get() == "":
            messagebox.showwarning("Error", "No name was selected for the chord.")
            return
        if self.chordName.get() in self.user_chords:
            messagebox.showwarning("Error", "Chord name already in use.")
            return
        chord = self.tab.giveCurrentChord() 
        if not chord:
            messagebox.showwarning("Error", "No chord was selected. Make sure a cell is selected on a line with a chord.")
            return
        self.user_chords[self.chordName.get()] = chord
        self.chordChoice['values'] = list(self.user_chords.keys())
        self.chordChoice.set(self.chordName.get())
        self.renderTab() 
    def insertChord(self):
        if self.chordChoice.get() == "":
            messagebox.showwarning("Error", "No chord was selected. Please select a chord from the dropdown box.")
            return
        print(self.user_chords)
        print(self.chordChoice.get())
        self.tab.insertChord(self.user_chords[self.chordChoice.get()])
        self.renderTab()
    def renderTab(self):
        # Clear the canvas before redrawing
        self.canvas.delete("all")
        
        spacingY = 10
        spacingX = 5
        cellsPerSegment = 30 
        noteSizeX = 30
        noteSizeY = 20
        wrappingSpacing = noteSizeY * self.tab.strings + 40  # Extra space for capo label
        tuningLabelWidth = 25  # Width for tuning labels
        
        # Display capo information if capo is set
        capo_offset = 0
        if self.tab.capo > 0:
            capo_offset = 20
            
        for tabSegment in range(math.ceil(self.tab.length / cellsPerSegment)):
            # Draw capo indicator if capo is set
            if self.tab.capo > 0:
                capo_y = tabSegment * wrappingSpacing
                self.canvas.create_text(tuningLabelWidth + 100, capo_y + 10, 
                                      text=f"Capo {self.tab.capo}", 
                                      fill="red", 
                                      font=("Helvetica", 11, "bold"),
                                      tags=("capo"))
            
            
            cellsInCurrLine = 0
            cellsLeftInFullTab = self.tab.length - (tabSegment*cellsPerSegment)
            if self.tab.length - (tabSegment * cellsPerSegment) >= 30:
                cellsInCurrLine = 30
            else: 
                cellsInCurrLine = cellsLeftInFullTab
            for string in range(self.tab.strings):
                # Draw tuning label for each string (clickable)
                tuning_note = self.tab.getTuning(string)
                currY1 = (string*noteSizeY + tabSegment * wrappingSpacing) + capo_offset
                
                # Choose color based on selection
                if self.selected_tuning == string:
                    label_color = "red"
                else:
                    label_color = "blue"
                    
                tuning_label = self.canvas.create_text(tuningLabelWidth/2, currY1 + noteSizeY/2, 
                                    text=tuning_note, fill=label_color, 
                                    font=("Helvetica", 10, "bold"),
                                    tags=("tuning", str(string)))
                
                
                for cell in range(cellsInCurrLine):
                    actualCell = cell+tabSegment*cellsPerSegment
                    currX1 = tuningLabelWidth + (cell*noteSizeX)
                    currY1 = (string*noteSizeY + tabSegment * wrappingSpacing) + capo_offset

                    # separate tags are needed so you can change the color of only the background 
                    cellTag = ("cell", "background", f"{string}-{actualCell}")
                    textTag = ("cell", "text", f"{string}-{actualCell}")

                    if (string, actualCell) == self.selected_cell: # if currently selected cell
                        self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#87CEEB", tags=cellTag)
                    else:
                        self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#585959", tags=cellTag)
                    fretValue = self.tab.getNote(string,actualCell)
                    if fretValue == -1: # if fret is empty, then display as empty (not as -1)
                        fretValue = ""
                    elif fretValue >= 100:  # Symbol codes
                        symbol_display = {
                            100: "b",
                            101: "h", 
                            102: "p",
                            103: "/",
                            104: "\\",
                            105: "~"
                        }
                        fretValue = symbol_display.get(fretValue, "")
                        
                    self.canvas.create_text((currX1 + currX1+noteSizeX)/2, (currY1 + currY1+noteSizeY)/2, 
                                            text=fretValue, fill="white", font=("Helvetica", 8, "bold"), tags=textTag)
        self.canvas.configure(scrollregion=self.canvas.bbox("all")) # resize scroll bar 
        self.canvas.tag_bind("cell", "<Button-1>", self.cellClick)
        self.canvas.tag_bind("cell", "<Enter>", self.cellHoverEnter)
        self.canvas.tag_bind("cell", "<Leave>", self.cellHoverLeave)
        self.canvas.tag_bind("tuning", "<Button-1>", self.tuningLabelClick)
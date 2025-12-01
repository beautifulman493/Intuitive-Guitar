import tkinter as tk
from tkinter import filedialog, messagebox
from GuitarTab import GuitarTab
import export
import presets
from TabCanvas import TabCanvas
from UserControls import UserControls
import ctypes
import sys
import os

def resource_path(relative_path):
    """ Get absolute path to resource, works for PyInstaller and dev. """
    try:
        base_path = sys._MEIPASS       # PyInstaller temp folder
    except Exception:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

class TabController:
    def __init__(self):
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1) # avoids windows scaling issue 
        except: 
            pass
        self.root = tk.Tk()
        self.root.title("Guitar Tab Creator")

        icon_path = resource_path(os.path.join("images", "appIcon.ico"))

        try:
            self.root.iconbitmap(icon_path)
        except Exception as e:
            print("Failed to load icon", e)

        self.screen_height = self.root.winfo_screenheight()
        presets.set_scale(self.screen_height) # set scaling so widgets are correct size for resolution 
        screen_width = self.root.winfo_screenwidth()
        starting_width = int(.66*1.4*self.screen_height)
        starting_height = int(.6*self.screen_height)
        starting_x = int((.5*screen_width)-(.5*starting_width))
        starting_y = int((.5*self.screen_height)-(.5*starting_height))
        self.root.geometry(f"{starting_width}x{starting_height}+{starting_x}+{starting_y}")

        self.tab = GuitarTab()
        self.selected_tuning = None  # Track the currently selected tuning label

        self.controls = UserControls(self.root, self)
        self.tabCanvas = TabCanvas(self.root, self) 
        

        #Add undo/redo stacks
        self.stackUndo = []
        self.stackRedo = []

        #Initialize clipboard for copy, cut, and paste
        self.clipboard = None

        self.root.bind("<Key>", self.keyPressed)
        self.root.bind("<Button-1>", lambda e: e.widget.focus_set()) 
        # self.tabCanvas.renderTab() 
        
    def changeCapo(self, value):
        """Change the capo position"""
        self.tab.capo = int(value)
        if self.tab.capo != 0: # if capo set
            self.tabCanvas.capoIndicator.configure(text=f"Capo at fret {self.tab.capo}")
            self.tabCanvas.capoIndicator.pack(before=self.tabCanvas.canvas)
        else:
            self.tabCanvas.capoIndicator.pack_forget()

    def changeTuningPreset(self, preset_name):
        """Change tuning based on preset selection"""
        current_presets = presets.tuning_presets[self.tab.strings]
        self.selected_tuning = None
        if preset_name in current_presets:
            # .copy() so that we are not using a reference. using a reference would mean that when we edit it, it will edit the presets 
            tuning = current_presets[preset_name].copy() 
            if len(tuning) == self.tab.strings:
                self.updateStack()
                self.tab.setTuning(tuning)
                self.tabCanvas.renderTab()
    
    def updateTuningDropdown(self):
        """Update the tuning dropdown options based on current string count"""
        # Get the menu from the OptionMenu
        tuningMenu = self.controls.tuning_modal.tuning_dropdown["menu"]
        tuningMenu.delete(0, "end")
        transposeMenu = self.controls.tuning_modal.transposeChoice["menu"]
        transposeMenu.delete(0, "end")
        
        # Add new options based on current string count
        current_presets = presets.tuning_presets[self.tab.strings]
        for preset in current_presets.keys():
            tuningMenu.add_command(label=preset, command=lambda value=preset: self.controls.tuning_modal.tuning_var.set(value) or self.changeTuningPreset(value))
            transposeMenu.add_command(label=preset, command=lambda value=preset: self.controls.tuning_modal.transpose_var.set(value))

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
        current_presets = presets.tuning_presets[new_string_count]
        first_preset = list(current_presets.keys())[0]  # Get first preset 
        self.tab.tuning = current_presets[first_preset]
        self.controls.tuning_modal.tuning_var.set(first_preset)
        self.controls.tuning_modal.transpose_var.set(first_preset)
        
        # Update tuning dropdown options
        self.updateTuningDropdown()
        self.selected_tuning = None
        self.tab.curr = []
        self.tabCanvas.renderTab()

    def keyPressed(self, event): 
        if isinstance(event.widget, tk.Entry): # prevent from typing in entry and typing number in cell at the same time 
            return 
        ctrl_pressed = (event.state & 0x4) != 0
        if ctrl_pressed:
            keysym = event.keysym.lower()
            if keysym == "z":
                self.undo()
                return "break"
            if keysym == "y":
                self.redo()
                return "break"
            if keysym == "c":
                self.copy()
                return "break"
            if keysym == "v":
                self.paste()
                return "break"
            if keysym == "d":
                self.deselectCell()
                return "break"
            if keysym == "x":
                self.cut()
                return "break"
            return
        if self.selected_tuning is not None: # if tuning label is selected 
            # Handle typing for tuning labels
            char = event.char
            if char.isalpha() or char == '#':
                current_tuning = self.tab.getTuning(self.selected_tuning)
                # Allow building up tuning string (e.g., "C" then "#" for "C#")
                if len(current_tuning) < 2:  # Limit to reasonable length
                    # ignore invalid notes eg: AB, E#, Q
                    if (current_tuning + char.upper() not in presets.notesReference):
                        return
                    self.updateStack()
                    new_tuning = current_tuning + char.upper()
                    self.tab.tuning[-(self.selected_tuning + 1)] = new_tuning
                    self.controls.tuning_modal.tuning_var.set("Custom")
                    presets.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                    self.tabCanvas.renderTab()
            elif event.keysym == "BackSpace":
                current_tuning = self.tab.getTuning(self.selected_tuning)
                if len(current_tuning) > 0:
                    self.updateStack()
                    new_tuning = current_tuning[:-1]
                    self.tab.tuning[-(self.selected_tuning + 1)] = new_tuning
                    self.controls.tuning_modal.tuning_var.set("Custom")
                    presets.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                    self.tabCanvas.renderTab()
            elif event.keysym == "Delete":
                self.updateStack()
                self.tab.tuning[-(self.selected_tuning + 1)] = ""
                self.controls.tuning_modal.tuning_var.set("Custom")
                presets.tuning_presets[self.tab.strings]["Custom"] = self.tab.tuning.copy() # save tuning under custom 
                self.tabCanvas.renderTab()
            
        else:
            coords = self.tab.getCurrCoords()
            if not coords:
                return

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
            elif event.keysym == "BackSpace":
                self.updateStack()
                self.tab.backspaceAllCells()
                # Update only the changed cells instead of full rerender
                for string_idx, col_idx in coords:
                    self.tabCanvas.updateCell(string_idx, col_idx)
        
    def deselectCell(self):
        """Deselect the currently selected cell or tuning label"""
        self.tabCanvas.removeSelectedCell() 
        self.tabCanvas.removeSelectedTuning()
    
    def insertSymbol(self, symbol_code):
        """Insert a symbol into the currently selected cell"""
        if not self.tab.getCurrCoords():
            return
        
        coords = self.tab.getCurrCoords()
        self.updateStack()
        numExtends = self.tab.addNote(symbol_code)
        # If tab was extended, full rerender
        if numExtends > 0:
            self.tabCanvas.renderTab()
            return
        # Update only the changed cells instead of full rerender
        for string_idx, col_idx in coords:
            self.tabCanvas.updateCell(string_idx, col_idx)
    
    def insertNumber(self, keyPressed):
        #If no cell is selected, return.
        coords = self.tab.getCurrCoords()
        if not coords:
            return
        
        #If the input isn't a digit, return.
        
        #Stops the function if the number in selected cell is greater than 99.
        current_notes = [self.tab.getNote(string, line) for string, line in coords]
        if any(note != -1 and note > 9 for note in current_notes):
            return

        new_values = []
        for note in current_notes:
            if note == -1:
                new_value = int(keyPressed)
            else:
                new_value = int(f"{note}{keyPressed}")
            if new_value > 99:
                return
            new_values.append(new_value)

        self.updateStack()
        #Add new number to the data structure and re-render the tab.
        numExtends = self.tab.addNote(new_values)
        # If tab was extended, full rerender
        if numExtends > 0:
            self.tabCanvas.renderTab()
            return
        # Update only the changed cells instead of full rerender
        for string_idx, col_idx in coords:
            self.tabCanvas.updateCell(string_idx, col_idx)
        
    def deleteCell(self):
        """Deletes content of current cell"""
        if not self.tab.getCurrCoords():
            return

        coords = self.tab.getCurrCoords()
        self.updateStack()
        self.tab.removeCurrNote()
        # Update only the changed cells instead of full rerender
        for string_idx, col_idx in coords:
            self.tabCanvas.updateCell(string_idx, col_idx)
    
    def undo(self):
        """Undoes previous input"""
        if (bool(self.stackUndo)):
            self.stackRedo.append(self.tab.createCopy())
            self.tab = self.stackUndo.pop()
            self.tab.curr = []
            self.tabCanvas.renderTab()
    
    def redo(self):
        """Redoes last undo"""
        if (bool(self.stackRedo)):
            self.stackUndo.append(self.tab.createCopy())
            self.tab = self.stackRedo.pop()
            self.tab.curr = []
            self.tabCanvas.renderTab()
    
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
                export.saveCSV(self.tab, filename)
                messagebox.showinfo("Save Successful", f"Tab saved to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Save Failed", f"Failed to save tab:\n{str(e)}")

    def loadTab(self):
        """load the guitar tab from the csv file"""
        try:
            # open file dialog to choose file
            filename = filedialog.askopenfilename(
                defaultextension=".csv",
                filetypes=[("Comma Seperated Values", "*.csv"), ("All files", "*.*")],
                title="Open Guitar Tab"
            )
            if filename:
                result = export.loadCSV(self.tab, filename)

                if not result:
                    messagebox.showerror("Load Failed", f"Failed to load tab from:\n{filename}")
                    return

                # is{num_strings, capo, tuning, user_chords}
                meta = result
                #self.changeStringCount(result["num_strings"])
                #update string count dropdown
                self.controls.tuning_modal.string_var.set(str(self.tab.strings))

                #update tuning dropdown
                self.updateTuningDropdown()

                #search for existing tuning preset
                tuning_list = meta.get("tuning", self.tab.tuning)
                current_presets = presets.tuning_presets[self.tab.strings]

                preset_name = None
                for name, notes in current_presets.items():
                    if notes == tuning_list:
                        preset_name = name
                        break

                # for custom tunings
                if preset_name is None:
                    current_presets["Custom"] = tuning_list.copy()
                    preset_name = "Custom"

                #update tuning_var and transpose_var 
                self.controls.tuning_modal.tuning_var.set(preset_name)
                self.controls.tuning_modal.transpose_var.set(preset_name)
                self.selected_tuning = None  # nothing currently selected

                # update chord combobox 
                chord_names = list(presets.user_chords.keys())
                self.controls.chordChoice['values'] = chord_names

                # auto-select first chord if any exist
                if chord_names:
                    self.controls.chordChoice.set(chord_names[0])
                self.changeCapo(result["capo"])
                self.controls.tuning_modal.capo_var.set(str(result["capo"]))
                #rerender
                self.tabCanvas.renderScreen()
                self.tabCanvas.renderTab()
                
                messagebox.showinfo("Load Successful", f"Tab loaded from:\n{filename}")
        except Exception as e:
            messagebox.showerror("Load Failed", f"Failed to load tab:\n{str(e)}")
            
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
                export.exportToASCII(self.tab, filename)
                messagebox.showinfo("Export Successful", f"Tab exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Failed to export tab:\n{str(e)}")

    def exportPDF(self):
        """Export the guitar tab to a PDF file"""
        try:
            # Open file dialog to choose save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                title="Export Guitar Tab as PDF"
            )
            
            # If user didn't cancel the dialog
            if filename:
                export.export_to_PDF(self.tab, filename)
                messagebox.showinfo("Export Successful", f"Tab exported to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"Failed to export tab:\n{str(e)}")

    def transposeTab(self):
        for i in range(self.tab.strings):
            srcTuning = self.tab.tuning 
            targetTuning = presets.tuning_presets[self.tab.strings][self.controls.tuning_modal.transpose_var.get()] 
            currSrcNote = srcTuning[-(i + 1)]
            currTargetNote = targetTuning[-(i + 1)]
            transposeDistance = presets.findTransposeDistance(currSrcNote, currTargetNote)
            self.tab.transposeString(i, transposeDistance)
        self.controls.tuning_modal.tuning_var.set(self.controls.tuning_modal.transpose_var.get())
        self.changeTuningPreset(self.controls.tuning_modal.transpose_var.get()) # this will also re-render 
    def saveChord(self):
        modal = self.controls.new_chord_modal
        if modal.chordName.get() == "":
            messagebox.showwarning("Error", "No name was selected for the chord.")
            return
        if modal.chordName.get() in presets.user_chords:
            messagebox.showwarning("Error", "Chord name already in use.")
            return
        
        chord = self.tab.giveCurrentChord() 
        presets.user_chords[modal.chordName.get()] = chord
        self.controls.chordChoice['values'] = list(presets.user_chords.keys())
        self.controls.chordChoice.set(modal.chordName.get())
        modal.hide()
        self.tabCanvas.renderTab() 
    def insertChord(self):
        if self.controls.chordChoice.get() == "":
            messagebox.showwarning("Error", "No chord was selected. Please select a chord from the dropdown box.")
            return
        if len(self.tab.getCurrCoords()) != 1:
            messagebox.showwarning("Error", "Chord insertion requires a single selected cell.")
            return
        self.updateStack()
        inserted = self.tab.insertChord(presets.user_chords[self.controls.chordChoice.get()])
        if not inserted:
            messagebox.showwarning("Error", "Chord insertion failed. Select a single target column.")
            return
        self.tabCanvas.renderTab() 

    def copy(self):
        """If contents of cell(s) is valid, copy to the clipboard"""
        
        coords = self.tab.getCurrCoords()
        if not coords:
            return

        #If only 1 cell is selected, copy
        if len(coords) == 1:
            
            string, col = coords[0]
            note = self.tab.getNote(string, col)

            if note == -1:
                return

            self.clipboard = {
                "type": "single",
                "data": note
            }
            return

        #If multiple cells are selected, copy
        strings = [s for s, c in coords]
        cols = [c for s, c in coords]

        min_string = min(strings)
        max_string = max(strings)
        min_col = min(cols)
        max_col = max(cols)
        block = []

        for s in range(min_string, max_string + 1):
            row = []
            for c in range(min_col, max_col + 1):
                row.append(self.tab.getNote(s, c))
            block.append(row)

        self.clipboard = {
            "type": "block",
            "data": block
        }
    
    def paste(self):
        """If clipboard is nonempty, paste contents to selected cell"""
        
        #If nothing in clipboard, return
        if not self.clipboard:
            return

        coords = self.tab.getCurrCoords()
        #If no cell is selected, return
        if not coords:
            return

        start_string, start_col = coords[0]
        self.updateStack()

        #If single value is copied, paste at selected cell
        if self.clipboard["type"] == "single":
            self.tab.data[start_string, start_col] = self.clipboard["data"]
            self.tabCanvas.updateCell(start_string, start_col)

        #If multiple values are copied, paste down and to the right starting at selected cell
        elif self.clipboard["type"] == "block":
            block = self.clipboard["data"]

            for row_offset, row in enumerate(block):
                for col_offset, value in enumerate(row):
                    target_string = start_string + row_offset
                    target_col = start_col + col_offset

                    if target_string < self.tab.strings and target_col < self.tab.length:
                        self.tab.data[target_string, target_col] = value

            self.tabCanvas.renderTab()
    
    def cut(self):
        """Copies and deletes contents of current cells"""
        coords = self.tab.getCurrCoords()
        
        if not coords:
            return
        
        self.copy()
        self.deleteCell()

if __name__ == "__main__": # replacement for main (it used to be a separate file)
    app = TabController()
    app.root.mainloop()
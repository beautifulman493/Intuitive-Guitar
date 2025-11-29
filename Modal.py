import tkinter as tk 
import presets

class Modal(tk.Toplevel):
    """Base modal class, inherited by a few classes within UserControls.py"""
    def __init__(self, root, title):
        super().__init__(root) # initialize the modal TopLevel

        self.hide() # hidden by default 
        self.title(title)
        # make x do same as button 
        self.protocol("WM_DELETE_WINDOW", self.hide) 

        self.resizable(False, False)

    def show(self):
        x = self.master.winfo_x() + presets.ui_size["modal_offset"]
        y = self.master.winfo_y() + presets.ui_size["modal_offset"]
        self.geometry(f"+{x}+{y}")

        self.deiconify()
        self.transient(self.master)
        self.grab_set()
        self.wait_window(self)
    def hide(self):
        self.withdraw()
        self.grab_release()


from typing import TYPE_CHECKING
import tkinter as tk
import math 
import presets

if TYPE_CHECKING: # allows for proper vscode autocomplete when using methods from GUI 
    from TabController import TabController

class TabCanvas:
    def __init__(self, root, controller: 'TabController'):

        self.controller = controller
        canvasFrame = tk.Frame(root)
        canvasFrame.pack()
        self.canvas = tk.Canvas(canvasFrame, width=950, height=500, bg="white")
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(canvasFrame)
        scrollbar.config(command=self.canvas.yview)
        self.canvas.config(yscrollcommand=scrollbar.set)
        root.unbind_class("Scrollbar", "<MouseWheel>")
        for widget in (self.canvas, scrollbar):
            widget.bind("<Enter>", lambda e: root.bind("<MouseWheel>", 
                                                                  lambda event: self.canvas.yview_scroll(-int(event.delta / 120), "units")))
            widget.bind("<Leave>", lambda e: root.unbind("<MouseWheel>") )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    def renderTab(self):
        # Clear the canvas before redrawing
        self.canvas.delete("all")

        tab = self.controller.tab
        selected_cell = self.controller.selected_cell
        selected_tuning = self.controller.selected_tuning 
        
        spacingY = 10
        spacingX = 5
        cellsPerSegment = 30 
        noteSizeX = 30
        noteSizeY = 20
        wrappingSpacing = noteSizeY * tab.strings + 40  # Extra space for capo label
        tuningLabelWidth = 25  # Width for tuning labels
        
        # Display capo information if capo is set
        capo_offset = 0
        if tab.capo > 0:
            capo_offset = 20
            
        for tabSegment in range(math.ceil(tab.length / cellsPerSegment)):
            # Draw capo indicator if capo is set
            if tab.capo > 0:
                capo_y = tabSegment * wrappingSpacing
                self.canvas.create_text(tuningLabelWidth + 100, capo_y + 10, 
                                      text=f"Capo {tab.capo}", 
                                      fill="red", 
                                      font=("Helvetica", 11, "bold"),
                                      tags=("capo"))
            
            cellsInCurrLine = 0
            cellsLeftInFullTab = tab.length - (tabSegment*cellsPerSegment)
            if tab.length - (tabSegment * cellsPerSegment) >= 30:
                cellsInCurrLine = 30
            else: 
                cellsInCurrLine = cellsLeftInFullTab
            for string in range(tab.strings):
                # Draw tuning label for each string (clickable)
                tuning_note = tab.getTuning(string)
                currY1 = (string*noteSizeY + tabSegment * wrappingSpacing) + capo_offset
                
                # Choose color based on selection
                if selected_tuning == string:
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
                    if (string, actualCell) == selected_cell: # if currently selected cell
                        self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#87CEEB", tags=cellTag)
                    else:
                        self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#585959", tags=cellTag)
                    fretValue = tab.getNote(string,actualCell)
                    if fretValue == -1: # if fret is empty, then display as empty (not as -1)
                        fretValue = ""
                    elif fretValue >= 100:  # Symbol codes
                        fretValue = presets.symbol_display.get(fretValue, "")
                        
                    self.canvas.create_text((currX1 + currX1+noteSizeX)/2, (currY1 + currY1+noteSizeY)/2, 
                                            text=fretValue, fill="white", font=("Helvetica", 8, "bold"), tags=textTag)
        self.canvas.configure(scrollregion=self.canvas.bbox("all")) # resize scroll bar 
        self.canvas.tag_bind("cell", "<Button-1>", self.cellClick)
        self.canvas.tag_bind("cell", "<Enter>", self.cellHoverEnter)
        self.canvas.tag_bind("cell", "<Leave>", self.cellHoverLeave)
        self.canvas.tag_bind("tuning", "<Button-1>", self.tuningLabelClick)

    def tuningLabelClick(self, event):
        """Handle click on tuning label to select it for editing"""
        tags = self.returnTags(event)
        
        if len(tags) > 0 and tags[0] == "tuning":
            string_index = int(tags[1])
            
            # Deselect previous tuning label if there is one
            self.removeSelectedTuning()
            
            # Deselect any selected cell
            self.removeSelectedCell()
            
            # Select the tuning label
            self.controller.selected_tuning = string_index
            self.canvas.itemconfig(f"tuning&&{string_index}", fill="red")

    def cellClick(self, event):
        stringIndex, lineIndex = map(int, self.returnTags(event)[2].split("-")) # map(int) makes them all ints instead of strings

        self.removeSelectedCell() 
        self.removeSelectedTuning()
        # Select the new cell
        cellIndex = self.returnTags(event)[2]
        self.canvas.itemconfig(f"background&&{cellIndex}", fill="#87CEEB")  # Light blue color 
        self.controller.selected_cell  = (stringIndex, lineIndex)
        self.controller.tab.curr = [stringIndex, lineIndex]
    
    def removeSelectedCell(self):
        selected_cell = self.controller.selected_cell 
        if selected_cell is not None:
            prev_cell = f"{selected_cell[0]}-{selected_cell[1]}"
            self.canvas.itemconfig(f"background&&{prev_cell}", fill="#585959")
            self.controller.selected_cell = None
            
    def removeSelectedTuning(self):
        if self.controller.selected_tuning is not None:
            self.canvas.itemconfig(f"tuning&&{self.controller.selected_tuning}", fill="blue")
            self.controller.selected_tuning = None 

    def returnTags(self, event):
        id = event.widget.find_withtag("current")
        return event.widget.gettags(id)
    
    def cellHoverEnter(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color if this cell is not selected
        if self.controller.selected_cell != (stringIndex, lineIndex):
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#808181") # change the background, not the text 
    
    def cellHoverLeave(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color back if this cell is not selected
        if self.controller.selected_cell != (stringIndex, lineIndex):
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#585959") # change the background, not the text
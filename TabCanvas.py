from typing import TYPE_CHECKING
import tkinter as tk
import math 
import presets

import time

if TYPE_CHECKING: # allows for proper vscode autocomplete when using methods from GUI 
    from TabController import TabController

class TabCanvas:
    def __init__(self, root, controller: 'TabController'):

        self.controller = controller
        canvasFrame = tk.Frame(root, borderwidth=presets.ui_size["canvas_frame_border"], 
                               relief="sunken", pady=presets.padding["canvas_frame"])
        canvasFrame.pack(fill=tk.BOTH, expand="True")
        self.canvas = tk.Canvas(canvasFrame)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.renderedSegments = set()
        self.cellsPerSegment = 1

        self.resize_debounce_id = None
        self.is_resizing = True # intentionally set true to fix unintentional renders at start 

        self.scrollbar = tk.Scrollbar(canvasFrame)
        self.scrollbar.config(command=self.canvas.yview)
        
        self.canvas.config(yscrollcommand=self.on_scroll)
        root.unbind_class("Scrollbar", "<MouseWheel>")
        for widget in (self.canvas, self.scrollbar):
            widget.bind("<Enter>", lambda e: root.bind("<MouseWheel>", 
                                                                  lambda event: self.canvas.yview_scroll(-int(event.delta / 120), "units")))
            widget.bind("<Leave>", lambda e: root.unbind("<MouseWheel>") )
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind("<Configure>", self.on_resize)
        
        # Add box select variables
        self.box_select_start = None
        self.box_select_rect = None
        
        # Add box select bindings
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_press)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)

    def renderScreen(self):
        """This is a new version of render tab that uses virtualization. Instead of rendering
        the entire tab, it just renders what is on screen. It will not rerender what was previously
        on screen though, so keep that in mind. renderTab will discard the old rendered data.
        Before, the program would struggle with like 5000 lines, but now I was able to get 
        it to run with 50 million lines with no issues."""

        uiSize = presets.ui_size # shorthand 
        colors = presets.colors
        tab = self.controller.tab
        selected_cells = self.controller.tab.curr
        selected_tuning = self.controller.selected_tuning 
        
        currentWidth = self.canvas.winfo_width()
        #cellsPerSegment = 30
        newCellsPerSegment = max(1,int(currentWidth / uiSize["cell_size_x"]) - 1) # account for tuning label 
        if (newCellsPerSegment != self.cellsPerSegment): # if cellsPerSegment has changed, then we need to rerender the tab 
            self.renderedSegments = set()
            self.canvas.delete("all")
        self.cellsPerSegment = newCellsPerSegment # keep up to date 
        segmentSize = uiSize["cell_size_y"] * tab.strings
        wrappingSpacing = segmentSize + uiSize["segment_spacing"] 
        tuningLabelWidth = uiSize["cell_size_x"]  # Width for tuning labels

        numSegments = math.ceil(tab.length / self.cellsPerSegment) 
        totalTabHeight = (wrappingSpacing * numSegments)

        # resize scroll bar if necessary 
        currScrollregion = self.canvas.cget("scrollregion")
        if currScrollregion: # don't split if cget returned empty string 
            currScrollregion = int(currScrollregion.split()[3])
        if totalTabHeight != currScrollregion:
            self.canvas.configure(scrollregion=(0,0,0,totalTabHeight)) 

        topScreen, bottomScreen = self.canvas.yview() 
        topScreen *= totalTabHeight
        bottomScreen *= totalTabHeight

        # this is the amount of extra off screen segments that will be rendered - this minimizes
        # the amount of flashing when scrolling. higher values may lag but are more visually stable 
        segmentPadding = 3

        firstVisibleSegment = max(0, int(topScreen/wrappingSpacing)-segmentPadding)
        lastVisibleSegment = min(numSegments-1, int(bottomScreen/wrappingSpacing)+segmentPadding)
        visibleSegments = set(range(firstVisibleSegment, lastVisibleSegment+1))
        toRender = visibleSegments - self.renderedSegments
        toRemove = self.renderedSegments - visibleSegments 
        self.renderedSegments = visibleSegments

        for i in toRemove:
            self.canvas.delete(f"segment-{i}")
        
        # Display capo information if capo is set
        capo_offset = 0
        if tab.capo > 0:
            capo_offset = 30
            
        for tabSegment in toRender:
            # Draw capo indicator if capo is set
            if tab.capo > 0:
                capo_y = tabSegment * wrappingSpacing
                self.canvas.create_text(tuningLabelWidth + 100, capo_y + 10, 
                                      text=f"Capo {tab.capo}", 
                                      fill="red", 
                                      font=("Helvetica", uiSize["tuning_label_font_size"], "bold"),
                                      tags=("capo", f"segment-{tabSegment}"))
            
            cellsInCurrLine = 0
            cellsLeftInFullTab = tab.length - (tabSegment*self.cellsPerSegment)
            if tab.length - (tabSegment * self.cellsPerSegment) >= self.cellsPerSegment:
                cellsInCurrLine = self.cellsPerSegment
            else: 
                cellsInCurrLine = cellsLeftInFullTab

            # draw box for tuning labels 
            segmentY1 = (tabSegment * wrappingSpacing) + capo_offset
            segmentY2 = segmentY1 + (uiSize["cell_size_y"] * tab.strings)
            labelBackground = self.canvas.create_rectangle(0,segmentY1,uiSize["cell_size_x"],segmentY2,fill=colors["button_grey"])
            
            for string in range(tab.strings):
                # Draw tuning label for each string (clickable)
                tuning_note = tab.getTuning(string)
                currY1 = (string*uiSize["cell_size_y"] + tabSegment * wrappingSpacing) + capo_offset
                
                # Choose color based on selection
                if selected_tuning == string:
                    label_color = colors["select"]
                else:
                    label_color = "white"
                    
                tuning_label = self.canvas.create_text(tuningLabelWidth/2, currY1 + uiSize["cell_size_y"]/2, 
                                    text=tuning_note, fill=label_color, 
                                    font=("Helvetica", uiSize["tuning_label_font_size"], "bold"),
                                    tags=("tuning", str(string)))
                
                for cell in range(cellsInCurrLine):
                    actualCell = cell+tabSegment*self.cellsPerSegment
                    currX1 = tuningLabelWidth + (cell*uiSize["cell_size_x"])
                    currY1 = (string*uiSize["cell_size_y"] + tabSegment * wrappingSpacing) + capo_offset

                    # separate tags are needed so you can change the color of only the background 
                    cellTag = ("cell", "background", f"{string}-{actualCell}", f"segment-{tabSegment}")
                    textTag = ("cell", "text", f"{string}-{actualCell}", f"segment-{tabSegment}")
                    if (string, actualCell) in selected_cells: # if currently selected cell
                        self.canvas.create_rectangle(currX1, currY1, currX1+uiSize["cell_size_x"], 
                                                     currY1+uiSize["cell_size_y"], fill=colors["select"], tags=cellTag)
                    else:
                        self.canvas.create_rectangle(currX1, currY1, currX1+uiSize["cell_size_x"], 
                                                     currY1+uiSize["cell_size_y"], fill=colors["cell"], tags=cellTag)
                    fretValue = tab.getNote(string,actualCell)
                    if fretValue == -1: # if fret is empty, then display as empty (not as -1)
                        fretValue = ""
                    elif fretValue >= 100:  # Symbol codes
                        fretValue = presets.symbol_display.get(fretValue, "")
                        
                    self.canvas.create_text((currX1 + currX1+uiSize["cell_size_x"])/2, (currY1 + currY1+uiSize["cell_size_y"])/2, 
                                            text=fretValue, fill="white", font=("Helvetica", uiSize["cell_font_size"], "bold"), tags=textTag)
        
        # Note: cellClick is now handled via on_mouse_press instead of tag_bind
        self.canvas.tag_bind("cell", "<Enter>", self.cellHoverEnter)
        self.canvas.tag_bind("cell", "<Leave>", self.cellHoverLeave)
        # Note: tuningLabelClick is now handled via on_mouse_press instead of tag_bind
        
    def renderTab(self):
        self.renderedSegments = set()
        self.canvas.delete("all")
        self.renderScreen() 

    def updateCell(self, string_idx, col_idx):
        """Update a single cell without full rerender - optimized for typing"""
        cellIndex = f"{string_idx}-{col_idx}"
        
        # Check if the cell is currently rendered (only update if visible)
        text_items = self.canvas.find_withtag(f"text&&{cellIndex}")
        if not text_items:
            # Cell is not currently visible, no need to update
            return
        
        # Get the current value from the tab
        fretValue = self.controller.tab.getNote(string_idx, col_idx)
        if fretValue == -1:
            fretValue = ""
        elif fretValue >= 100:  # Symbol codes
            fretValue = presets.symbol_display.get(fretValue, "")
        
        # Update just the text of the cell
        self.canvas.itemconfig(f"text&&{cellIndex}", text=fretValue)

    def on_mouse_press(self, event):
        """Start box select"""
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        self.box_select_start = (x, y)

    def on_mouse_drag(self, event):
        """Draw selection box while dragging"""
        if self.box_select_start is None:
            return
        
        # Convert canvas coordinates
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        
        # Remove old rectangle if it exists
        if self.box_select_rect:
            self.canvas.delete(self.box_select_rect)
        
        # Draw new rectangle
        x1, y1 = self.box_select_start
        self.box_select_rect = self.canvas.create_rectangle(
            x1, y1, x, y,
            outline="blue",
            width=2,
            dash=(5, 5),
            tags="selection_box"
        )

    def on_mouse_release(self, event):
        """Complete box select OR handle single cell click"""
        if self.box_select_start is None:
            return
    
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        x1, y1 = self.box_select_start
    
        # Check if this was a click or a drag
        if abs(x - x1) < 5 and abs(y - y1) < 5:
            # Single click - check what was clicked
            items = self.canvas.find_overlapping(x, y, x, y)
            for i in items:
                tags = self.canvas.gettags(i)
                if "cell" in tags:
                    self.cellClick(event, tags)
                elif "tuning" in tags:
                    self.tuningLabelClick(event)
        else:
            # Box select - select all cells in the box
            self.removeSelectedCell()
            self.removeSelectedTuning()
            
            min_x, max_x = min(x1, x), max(x1, x)
            min_y, max_y = min(y1, y), max(y1, y)
            
            selected_cells = []
            items = self.canvas.find_overlapping(min_x, min_y, max_x, max_y)
            for item in items:
                tags = self.canvas.gettags(item)
                if "cell" in tags and "background" in tags:
                    for tag in tags:
                        if "-" in tag and tag[0].isdigit():
                            parts = tag.split("-")
                            if len(parts) == 2:
                                try:
                                    string_idx = int(parts[0])
                                    col_idx = int(parts[1])
                                    selected_cells.append((string_idx, col_idx))
                                except ValueError:
                                    pass
            
            selected_cells = sorted(list(set(selected_cells)))
            
            if selected_cells:
                self.controller.tab.curr = selected_cells
                for string_idx, col_idx in selected_cells:
                    cellIndex = f"{string_idx}-{col_idx}"
                    self.canvas.itemconfig(f"background&&{cellIndex}", fill="#87CEEB")
        
        # Clean up
        if self.box_select_rect:
            self.canvas.delete(self.box_select_rect)
        self.box_select_rect = None
        self.box_select_start = None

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
            self.canvas.itemconfig(f"tuning&&{string_index}", fill=presets.colors["select"])

    def cellClick(self, event, tags):
        cellIndex = tags[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-")) 
        self.removeSelectedCell() 
        self.removeSelectedTuning()
        self.canvas.itemconfig(f"background&&{cellIndex}", fill="#87CEEB") 
        self.controller.tab.curr = [(stringIndex, lineIndex)]
    
    def removeSelectedCell(self):
        selected_cells = self.controller.tab.curr
        for cell in selected_cells:
            prev_cell = f"{cell[0]}-{cell[1]}"
            self.canvas.itemconfig(f"background&&{prev_cell}", fill="#585959")
        self.controller.tab.curr = []
            
    def removeSelectedTuning(self):
        if self.controller.selected_tuning is not None:
            self.canvas.itemconfig(f"tuning&&{self.controller.selected_tuning}", fill="white")
            self.controller.selected_tuning = None 

    def returnTags(self, event):
        id = event.widget.find_withtag("current") # return widget mouse is currently over 
        return event.widget.gettags(id)
    
    def cellHoverEnter(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color if this cell is not selected
        if (stringIndex, lineIndex) not in self.controller.tab.curr:
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#808181") # change the background, not the text 
    
    def cellHoverLeave(self, event):
        cellIndex = self.returnTags(event)[2]
        stringIndex, lineIndex = map(int, cellIndex.split("-"))
        # Only change color back if this cell is not selected
        if (stringIndex, lineIndex) not in self.controller.tab.curr:
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#585959") # change the background, not the text 
    def on_resize(self, event):
        """Rerenders for resizing, while applying debounce. Without debouncing, the window lags way more when
        resizing. This does come with the downside that it takes a second to rerender when resizing, however it 
        keeps it feeling responsive, which makes this worthwhile in my opinion. Unfortunately even with this 
        optimization, resizing is still laggy. I think it's basically just from tkinters backend rescaling behavior,
        it struggles when you resize a window that contains a canvas with 1000s of rectangles in it."""
        if event.widget != self.canvas:
            return
        self.is_resizing = True
        if self.resize_debounce_id:
            self.controller.root.after_cancel(self.resize_debounce_id)

        # self.canvas.delete("all") 
        # self.renderedSegments.clear() # this fixes the lag, however makes everything blank while resizing 

        self.resize_debounce_id = self.controller.root.after(150, self.resize_done)
    def resize_done(self):
        self.renderScreen()
        self.is_resizing = False
    def on_scroll(self, first, last):
            self.scrollbar.set(first, last) 
            # I found that on_scroll is called when resizing the window, so this part prevents it from creating a 
            # double render. Rerendering is already handled by root.bind("<Configure>", self.on_resize)
            if not self.is_resizing: 
                self.renderScreen()
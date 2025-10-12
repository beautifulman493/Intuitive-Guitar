import tkinter as tk
from GuitarTab import GuitarTab
class GUI:
    
    def __init__(self):
        root = tk.Tk()
        self.tab = GuitarTab()
        self.selected_cell = None  # Track the currently selected cell
        self.canvas = tk.Canvas(root, width=800, height=400, bg="white")
        self.canvas.pack(pady=20, padx=20)
        
        # Add deselect button
        deselect_button = tk.Button(root, text="Deselect", command=self.deselectCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        deselect_button.pack(pady=10)
        # Add delete button
        delete_button = tk.Button(root, text="Delete", command=self.deleteCell, 
                                      bg="#ff6b6b", fg="white", font=("Helvetica", 12, "bold"))
        delete_button.pack(pady=10)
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
        self.renderTab()
        root.mainloop()

    def returnTags(self, event):
        id = event.widget.find_withtag("current")
        return event.widget.gettags(id)
    
    def cellClick(self, event):
        stringIndex, lineIndex = map(int, self.returnTags(event)[2].split("-")) # map(int) makes them all ints instead of strings
        print("CELL INDEX:", stringIndex, lineIndex)
        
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
        if self.selected_cell is None:
            return
        numPressed = event.char
        if numPressed.isdigit():
            self.insertNumber(numPressed)
        elif event.keysym == "Delete":
            self.deleteCell()
        
    def deselectCell(self):
        """Deselect the currently selected cell"""
        if self.selected_cell is not None:
            cellIndex = f"{self.selected_cell[0]}-{self.selected_cell[1]}"
            self.canvas.itemconfig(f"background&&{cellIndex}", fill="#585959")
            self.selected_cell = None
            print("Cell deselected") 
    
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
        
        #Add new number to the data structure and re-render the tab.
        # self.tab.curr = [string, line]
        self.tab.addNote(newNum)
        self.renderTab()
        
    def deleteCell(self):
        """Deletes content of current cell"""
        if self.selected_cell is not None:
            self.tab.removeCurrNote()
            self.renderTab()
            print("Content deleted")

    def renderTab(self):
        spacingY = 10
        spacingX = 5
        noteSizeX = 30
        noteSizeY = 20
        for string in range(self.tab.strings):
            for line in range(self.tab.length):
                currX1 = (line*noteSizeX)
                currY1 = (string*noteSizeY)

                # separate tags are needed so you can change the color of only the background 
                cellTag = ("cell", "background", f"{string}-{line}")
                textTag = ("cell", "text", f"{string}-{line}")

                if (string, line) == self.selected_cell: # if currently selected cell
                    self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#87CEEB", tags=cellTag)
                else:
                    self.canvas.create_rectangle(currX1, currY1, currX1+noteSizeX, currY1+noteSizeY, fill="#585959", tags=cellTag)
                fretValue = self.tab.getNote(string,line)
                if fretValue == -1: # if fret is empty, then display as empty (not as -1)
                    fretValue = ""
                self.canvas.create_text((currX1 + currX1+noteSizeX)/2, (currY1 + currY1+noteSizeY)/2, 
                                        text=fretValue, fill="white", font=("Helvetica", 8, "bold"), tags=textTag)
                
        self.canvas.tag_bind("cell", "<Button-1>", self.cellClick)
        self.canvas.tag_bind("cell", "<Enter>", self.cellHoverEnter)
        self.canvas.tag_bind("cell", "<Leave>", self.cellHoverLeave)
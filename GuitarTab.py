import numpy as np

class GuitarTab:
    """Guitar tab data structure that holds the relevant states of the tab"""
    def __init__(self, strings=6, length=184):
        self.strings = strings
        self.length = length
        self.data = np.zeros((strings, length)) - 1   #-1 means no tab
        self.curr = [(0, 0)]  # list of (string, column) coordinates
        # Standard tuning for 6 strings (low to high): E A D G B E
        self.tuning = ['E', 'A', 'D', 'G', 'B', 'E']
        self.capo = 0  # Capo position (0 = no capo)
        self.EXTEND = 50

    def setTuning(self, tuning_list):
        """Set the tuning for all strings"""
        if len(tuning_list) == self.strings:
            self.tuning = tuning_list
        else:
            raise ValueError(f"Tuning list must have {self.strings} strings")
    
    def getTuning(self, string_index):
        """Get the tuning for a specific string"""
        if string_index < len(self.tuning):
            return self.tuning[-(string_index + 1)] # reverse order to match with typical tab notation 
        return ''

    def getCurrCoords(self):
        """Public accessor for current coordinates."""
        return list(self.curr)

    def addNote(self, note):
        """Adds note at current coordinates"""
        coords = self.getCurrCoords()
        numExtends = 0
        if not coords:
            return -1
        if isinstance(note, (list, tuple, np.ndarray)):
            if len(note) != len(coords):
                raise ValueError("Length of note list must match number of selected cells")
            notes = list(note)
        else:
            notes = [note] * len(coords)
        for (string_idx, column_idx), value in zip(coords, notes):
            while column_idx >= self.length:
                self.doubleLength()
            if column_idx + self.EXTEND >= self.length:
                self.extendLength(self.EXTEND)
                numExtends += 1
            self.data[string_idx, column_idx] = value
        return numExtends

    def removeCurrNote(self):
        coords = self.getCurrCoords()
        for string_idx, column_idx in coords:
            self.data[string_idx, column_idx] = -1
    
    def getNote(self, string, line):
        return int(self.data[string, line]) # numpy uses floats, so return as int 
    
    def __str__(self):
        return str(self.data)
    
    def extendLength(self, extraLength):
        new_length = self.length + extraLength
        new_data = np.zeros((self.strings, new_length)) - 1
        new_data[:, :self.length] = self.data

        self.data = new_data
        self.length = new_length

    def doubleLength(self):
        new_length = self.length * 2
        new_data = np.zeros((self.strings, new_length)) - 1  
        new_data[:, :self.length] = self.data                 

        self.data = new_data
        self.length = new_length

    def transposeString(self, string, distance):
        for i in range(self.length):
            if (self.data[string, i] < 100 and self.data[string, i] != -1):
                self.data[string, i] += -distance 
            if (self.data[string, i] < -1): # fix any notes that were transposed under -1 
                self.data[string, i] = -1

    def createCopy(self):
        tabClone = GuitarTab(self.strings, self.length)
        tabClone.data = np.copy(self.data)

        tabClone.tuning = self.tuning
        tabClone.curr = self.getCurrCoords()
        tabClone.capo = self.capo
        return tabClone
    
    def insertChord(self, chord): # will work with any number of strings 
        coords = self.getCurrCoords()
        if len(coords) != 1:
            return False
        column_idx = coords[0][1]
        while column_idx >= self.length:
            self.doubleLength()
        if column_idx + self.EXTEND >= self.length:
            self.extendLength(self.EXTEND)
        for i in range(min(len(chord), self.strings)):
            self.data[i, column_idx] = chord[i]
        return True
    
    def giveCurrentChord(self):
        """Returns the current 'chord' as a list"""
        chord = []
        hasNotes = False
        coords = self.getCurrCoords()
        if len(coords) != 1:
            return False
        column_idx = coords[0][1]
        for i in range(self.strings):
            note = self.getNote(i, column_idx)
            chord.append(note)
            if note != -1:
                hasNotes = True
        if hasNotes:
            return chord 
        else:
            return False
    def backspaceAllCells(self):
        coords = self.getCurrCoords()
        for string_idx, column_idx in coords:
            # ignore symbols 
            if self.data[string_idx, column_idx] > 9 and self.data[string_idx, column_idx] < 100:
                self.data[string_idx, column_idx] = self.data[string_idx, column_idx] // 10
            else:
                self.data[string_idx, column_idx] = -1


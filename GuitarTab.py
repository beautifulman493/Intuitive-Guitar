import numpy as np

class GuitarTab:
    def __init__(self, strings=6, length=5000):
        self.strings = strings
        self.length = length
        self.data = np.zeros((strings, length)) - 1   #-1 means no tab
        self.curr = [(0, 0)]  # list of (string, column) coordinates
        # Standard tuning for 6 strings (low to high): E A D G B E
        self.tuning = ['E', 'A', 'D', 'G', 'B', 'E']
        self.capo = 0  # Capo position (0 = no capo)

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

    def _normalize_curr(self):
        """Return current coordinates as list of (string, column) tuples."""
        if self.curr is None:
            self.curr = []
            return []
        if (
            isinstance(self.curr, (list, tuple))
            and len(self.curr) == 2
            and all(isinstance(x, (int, np.integer)) for x in self.curr)
        ):
            normalized = [(int(self.curr[0]), int(self.curr[1]))]
            self.curr = normalized
            return normalized.copy()
        normalized = []
        for coord in self.curr:
            if (
                isinstance(coord, (list, tuple, np.ndarray))
                and len(coord) == 2
            ):
                string_idx, column_idx = coord
                normalized.append((int(string_idx), int(column_idx)))
            else:
                raise ValueError("curr must contain coordinate pairs")
        self.curr = normalized
        return normalized.copy()

    def getCurrCoords(self):
        """Public accessor for current coordinates."""
        return self._normalize_curr()

    def addNote(self, note):
        """Adds note at current coordinates"""
        coords = self._normalize_curr()
        if not coords:
            return
        if isinstance(note, (list, tuple, np.ndarray)):
            if len(note) != len(coords):
                raise ValueError("Length of note list must match number of selected cells")
            notes = list(note)
        else:
            notes = [note] * len(coords)
        for (string_idx, column_idx), value in zip(coords, notes):
            while column_idx >= self.length:
                self.doubleLength()
            self.data[string_idx, column_idx] = value

    def removeNote(self, lengthIdx, stringIdx):
        self.editNote(lengthIdx, stringIdx, -1)

    def removeCurrNote(self):
        coords = self._normalize_curr()
        for string_idx, column_idx in coords:
            self.data[string_idx, column_idx] = -1
    
    def getNote(self, string, line):
        return int(self.data[string, line]) # numpy uses floats, so return as int 
    
    def __str__(self):
        return str(self.data)
    
    def doubleLength(self):
        new_length = self.length * 2
        new_data = np.zeros((self.strings, new_length)) - 1  
        new_data[:, :self.length] = self.data                 

        self.data = new_data
        self.length = new_length

    def transposeString(self, string, distance):
        for i in range(self.length):
            if (self.data[string, i] != -1):
                self.data[string, i] += -distance 
            if (self.data[string, i] < -1): # fix any notes that were transposed under -1 
                self.data[string, i] = -1

    def createCopy(self):
        tabClone = GuitarTab(self.strings, self.length)
        tabClone.data = np.copy(self.data)

        tabClone.tuning = self.tuning
        tabClone.curr = self._normalize_curr()
        tabClone.capo = self.capo
        return tabClone
    
    def insertChord(self, chord): # will work with any number of strings 
        coords = self._normalize_curr()
        if len(coords) != 1:
            return False
        column_idx = coords[0][1]
        while column_idx >= self.length:
            self.doubleLength()
        for i in range(len(chord)):
            self.data[i, column_idx] = chord[i]
        return True
    def giveCurrentChord(self):
        """Returns the current 'chord' as a list"""
        chord = []
        hasNotes = False
        coords = self._normalize_curr()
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
        


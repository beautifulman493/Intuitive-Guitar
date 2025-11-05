import numpy as np

class GuitarTab:
    def __init__(self, strings=6, length=500):
        self.strings = strings
        self.length = length
        self.data = np.zeros((strings, length)) - 1   #-1 means no tab
        self.curr = [0,0] # string, column 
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

    def addNote(self, note): 
        """Adds note at current position"""
        if self.curr[1] < self.length:
            self.data[self.curr[0], self.curr[1]] = note
        else:
            self.doubleLength()
            self.addNote(note)

    def removeNote(self, lengthIdx, stringIdx):
        self.editNote(lengthIdx, stringIdx, -1)

    def removeCurrNote(self):
        self.data[self.curr[0], self.curr[1]] = -1
    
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
                self.data[string, i] += distance 
            if (self.data[string, i] < -1): # fix any notes that were transposed under -1 
                self.data[string, i] = -1

    def createCopy(self):
        tabClone = GuitarTab(self.strings, self.length)
        for string in range(self.strings):
            for idx in range(self.length):
                if (self.data[string, idx] != -1):
                    tabClone.curr = [string, idx]
                    tabClone.addNote(self.data[string, idx])
        tabClone.tuning = self.tuning
        tabClone.curr = self.curr
        tabClone.capo = self.capo
        return tabClone
    
    def insertChord(self, chord): # will work with any number of strings 
        for i in range(len(chord)):
            self.data[i, self.curr[1]] = chord[i]
    def giveCurrentChord(self):
        """Returns the current 'chord' as a list"""
        chord = []
        hasNotes = False
        for i in range(self.strings):
            note = self.getNote(i, self.curr[1])
            chord.append(note)
            if note != -1:
                hasNotes = True
        if hasNotes:
            return chord 
        else:
            return False
        


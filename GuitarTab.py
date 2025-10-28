import numpy as np

class GuitarTab:
    def __init__(self, strings=6, length=12):
        self.strings = strings
        self.length = length
        self.data = np.zeros((strings, length)) - 1   #-1 means no tab
        self.curr = [0,0] # string, column 
        # Standard tuning for 6 strings (low to high): E A D G B E
        self.tuning = ['E', 'A', 'D', 'G', 'B', 'E']

    def setTuning(self, tuning_list):
        """Set the tuning for all strings"""
        if len(tuning_list) == self.strings:
            self.tuning = tuning_list
        else:
            raise ValueError(f"Tuning list must have {self.strings} strings")
    
    def getTuning(self, string_index):
        """Get the tuning for a specific string"""
        if string_index < len(self.tuning):
            return self.tuning[string_index]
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

    def formattedPrint(self):
        for string in range(self.strings):
            for idx in range(self.curr):
                if self.data[string][idx] >= 0:
                    print(int(self.data[string][idx]), end=" ")
                else:
                    print('-', end=" ")
                    #The 2 character numbers mess with the spacing currently, need to address that
            print('\n')




# #Testing
# tab = GuitarTab(strings=6, length=4)

# print(tab)
# print('\n')

# tab.addNote(0, 1)
# tab.addNote(1, 2)
# tab.addNote(2, 3)

# print(tab)
# print('\n')

# tab.editNote(1, 1, 4)
# print(tab)
# print('\n')

# tab.removeNote(0, 0)
# print(tab)
# print('\n')

# tab.addNote(0, 5)

# print(tab)
# print('\n')

# tab.addNote(0, 6)
# print(tab)
# print('\n')

# print(tab.curr)
# print('\n')

# tab.formattedPrint()
# print('\n')

# for i in range(24):
#     tab.addNote(tab.curr % 6, tab.curr)

# tab.formattedPrint()

# print(tab.length)
# print(tab.curr)


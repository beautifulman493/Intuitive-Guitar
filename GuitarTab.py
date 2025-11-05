import numpy as np
import csv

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

    def formattedPrint(self):
        for string in range(self.strings):
            for idx in range(self.curr):
                if self.data[string][idx] >= 0:
                    print(int(self.data[string][idx]), end=" ")
                else:
                    print('-', end=" ")
                    #The 2 character numbers mess with the spacing currently, need to address that
            print('\n')
    
    def exportToASCII(self, filename, notes_per_line=60, min_positions=50):
        """
        Export the guitar tab to a text file in ASCII format.
        
        Args:
            filename: Path to the output file
            notes_per_line: Number of note positions per line (default 60)
            min_positions: Minimum number of positions to show (default 50)
        """
        # Find the rightmost note position
        max_pos = 0
        for string in range(self.strings):
            for pos in range(self.length):
                if self.data[string, pos] >= 0:
                    max_pos = max(max_pos, pos)
        
        # Add some buffer space after the last note
        if max_pos > 0:
            max_pos = max_pos + 5
        
        # Ensure we show at least min_positions, but expand if needed
        max_pos = max(max_pos, min_positions)
        max_pos = min(max_pos, self.length)  # Don't exceed actual length
        
        with open(filename, 'w') as f:
            # Write header
            f.write("=" * 70 + "\n")
            f.write("Guitar Tab\n")
            f.write("=" * 70 + "\n")
            
            # Write capo information if capo is used
            if self.capo > 0:
                f.write(f"Capo: {self.capo}\n")
            
            f.write("\n")
            
            # Split into chunks for readability
            start_pos = 0
            chunk_number = 1
            
            while start_pos < max_pos:
                end_pos = min(start_pos + notes_per_line, max_pos)
                
                # Write chunk header if multiple chunks
                if max_pos > notes_per_line:
                    f.write(f"[Part {chunk_number}]\n")
                
                # Build each string line
                for string in range(self.strings):
                    # Get tuning for this string (strings are stored low to high)
                    tuning = self.getTuning(string)
                    # Pad tuning to 2 characters for alignment
                    tuning_str = tuning.ljust(2)
                    
                    # Start with tuning label and pipe
                    line = f"{tuning_str}|"
                    
                    # Add notes/dashes for this chunk
                    for pos in range(start_pos, end_pos):
                        note = int(self.data[string, pos])
                        if note >= 0:
                            # Format note with proper spacing (3 chars per position)
                            if note < 10:
                                line += f"-{note}-"
                            else:
                                line += f"{note}-"
                        else:
                            line += "---"
                    
                    # Close the line with a pipe
                    line += "|\n"
                    f.write(line)
                
                # Add blank line between chunks
                f.write("\n")
                start_pos = end_pos
                chunk_number += 1
            
            # Write footer
            f.write("=" * 70 + "\n")

    def saveCSV(self, filename="SavedFile"):
        with open(filename, 'w', newline='') as csvfile:
            csv_writer = csv.writer(csvfile, delimiter = ' ')
            csv_writer.writerows(self.data)

    def loadCSV(self, filename):
        import os

        #If the file doesn't exist, raise an error
        if not os.path.exists(filename):
            raise FileNotFoundError(f"Couldn't find file: {filename}")
        
        try:
            
            tab_data = np.loadtxt(filename, delimiter = ' ', dtype = float)
            
            #if there is no data, raise an error
            if tab_data.size == 0:
                raise ValueError("Input file is either empty or has invalid data")

            #If there 2 dimensions (rows, and columns) raise an error
            if len(tab_data.shape) != 2:
                raise ValueError("Input file doesn't have 2D table")
            
            #If there are any characters that aren't numbers raise an error
            if np.isnan(tab_data).any():
                raise ValueError("Input File contains non-numeric values.")

            rows, cols = tab_data.shape
            
            #If the csv has valid format for a tab, set the data structure's attributes == input file attributes
            self.strings = rows
            self.length = cols
            self.data = tab_data
            print("File loaded successfully")
            return True

        except FileNotFoundError as e:
            print(f"FileNotFoundError: {e}")
            return False

        except ValueError as e:
            print(f"Input file had an invalid format: {e}")
            return False
        
        except Exception as e:
            print(f"Unexpected problem while loading file: {e}")
            return False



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
        print(chord)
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


import numpy as np

class GuitarTab:
    def __init__(self, strings=6, length=12):
        self.strings = strings
        self.length = length
        self.data = np.zeros((strings, length)) - 1   #-1 means no tab
        self.curr = 0                                 

    def addLine(self, stringIdx, fret):
        if self.curr < self.length:
            self.data[stringIdx, self.curr] = fret
            self.curr += 1
        else:
            self.doubleLength()
            self.addTab(stringIdx, fret)

    def editLine(self, lengthIdx, stringIdx, fret):
        if 0 <= lengthIdx < self.length and 0 <= stringIdx < self.strings:
            self.data[stringIdx, lengthIdx] = fret
        else:
            print("Invalid indices for edit.")


    def removeLine(self, lengthIdx, stringIdx):
        self.editTab(lengthIdx, stringIdx, -1)
    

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




#Testing
tab = GuitarTab(strings=6, length=4)

print(tab)
print('\n')

tab.addTab(0, 1)
tab.addTab(1, 2)
tab.addTab(2, 3)

print(tab)
print('\n')

tab.editTab(1, 1, 4)
print(tab)
print('\n')


tab.removeTab(0, 0)
print(tab)
print('\n')

tab.addTab(0, 5)

print(tab)
print('\n')

tab.addTab(0, 6)
print(tab)
print('\n')

print(tab.curr)
print('\n')

tab.formattedPrint()
print('\n')

for i in range(24):
    tab.addTab(tab.curr % 6, tab.curr)

tab.formattedPrint()

print(tab.length)
print(tab.curr)


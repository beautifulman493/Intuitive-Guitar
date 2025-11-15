import csv
import numpy as np
import presets
from fpdf import FPDF
def formattedPrint(tab):
        for string in range(tab.strings):
            for idx in range(tab.length):
                if tab.data[string][idx] >= 0:
                    print(int(tab.data[string][idx]), end=" ")
                else:
                    print('-', end=" ")
                    #The 2 character numbers mess with the spacing currently, need to address that
            print('\n')
    
def exportToASCII(tab, filename, notes_per_line=60, min_positions=50):
    """
    Export the guitar tab to a text file in ASCII format.
    
    Args:
        filename: Path to the output file
        notes_per_line: Number of note positions per line (default 60)
        min_positions: Minimum number of positions to show (default 50)
    """
    # Find the rightmost note position
    max_pos = 0
    for string in range(tab.strings):
        for pos in range(tab.length):
            if tab.data[string, pos] >= 0:
                max_pos = max(max_pos, pos)
    
    # Add some buffer space after the last note
    if max_pos > 0:
        max_pos = max_pos + 5
    
    # Ensure we show at least min_positions, but expand if needed
    max_pos = max(max_pos, min_positions)
    max_pos = min(max_pos, tab.length)  # Don't exceed actual length
    
    with open(filename, 'w') as f:
        # Write header
        f.write("=" * 70 + "\n")
        f.write("Guitar Tab\n")
        f.write("=" * 70 + "\n")
        
        # Write capo information if capo is used
        if tab.capo > 0:
            f.write(f"Capo: {tab.capo}\n")
        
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
            for string in range(tab.strings):
                # Get tuning for this string (strings are stored low to high)
                tuning = tab.getTuning(string)
                # Pad tuning to 2 characters for alignment
                tuning_str = tuning.ljust(2)
                
                # Start with tuning label and pipe
                line = f"{tuning_str}|"
                
                # Add notes/dashes for this chunk
                for pos in range(start_pos, end_pos):
                    note = int(tab.data[string, pos])
                    if note >= 0:
                        # Format note with proper spacing (3 chars per position)
                        if note >= 100 and note <106:
                            value = note % 100
                            line += "-"+presets.symbols[int(value)][1]+"-"
                        elif note < 10:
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

def saveCSV(tab, filename="SavedFile"):
    with open(filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile, delimiter = ' ')
        csv_writer.writerows(tab.data)

def loadCSV(tab, filename):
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
        tab.strings = rows
        tab.length = cols
        tab.data = tab_data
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
    

def export_to_PDF(tab, filename="fpdf_example.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Courier", size=12)
    pdf.set_auto_page_break(auto=True, margin=15)
    tab_lines = [] 
    index = 0


    notes_per_line=23
    min_positions=23


    # Find the rightmost note position
    max_pos = 0
    for string in range(tab.strings):
        for pos in range(tab.length):
            if tab.data[string, pos] >= 0:
                max_pos = max(max_pos, pos)
    
    # Add some buffer space after the last note
    if max_pos > 0:
        max_pos = max_pos + 5
    
    # Ensure we show at least min_positions, but expand if needed
    max_pos = max(max_pos, min_positions)
    max_pos = min(max_pos, tab.length)  # Don't exceed actual length
    

    # Write header
    tab_lines.append("=" * 70)
    tab_lines.append("Guitar Tab")
    tab_lines.append("=" * 70)
    
    # Write capo information if capo is used
    if tab.capo > 0:
        tab_lines.append(f"Capo: {tab.capo}")
    tab_lines.append("") 
        
    # Split into chunks for readability
    start_pos = 0
    chunk_number = 1
        
 
    while start_pos < max_pos:
        end_pos = min(start_pos + notes_per_line, max_pos)
        
        # Write chunk header if multiple chunks
        if max_pos > notes_per_line:
            tab_lines.append(f"[Part {chunk_number}]")
        
        # Build each string line
        for string in range(tab.strings):
            # Get tuning for this string (strings are stored low to high)
            tuning = tab.getTuning(string)
            # Pad tuning to 2 characters for alignment
            tuning_str = tuning.ljust(2)
            
            # Start with tuning label and pipe
            line = f"{tuning_str}|"

            # Add notes/dashes for this chunk
            for pos in range(start_pos, end_pos):
                note = int(tab.data[string, pos])
                if note >= 0:
                    # Format note with proper spacing (3 chars per position)
                    if note >= 100 and note <106:
                        value = note % 100
                        line += "-"+presets.symbols[int(value)][1]+"-"
                    elif note < 10:
                        line += f"-{note}-"
                    else:
                        line += f"{note}-"
                else:
                    line += "---"
            
            # Close the line with a pipe
            line += "|"
            tab_lines.append(line)
        
        # Add blank line between chunks
        tab_lines.append("")
        start_pos = end_pos
        chunk_number += 1
    

    for line in tab_lines:
        if line is None:
            continue
        pdf.cell(0, pdf.font_size * 1.2, txt=line, ln=1)

    pdf.output(filename)

    print(f"PDF '{filename}' created successfully using FPDF.")




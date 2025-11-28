import csv
import numpy as np
import presets
from fpdf import FPDF
import json
import os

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
    chords_json = json.dumps(presets.user_chords)
    topLine = [
        tab.strings,            # # of strings
        tab.capo,               #capo fret
        "/".join(tab.tuning),             # tuning as a single string (need to expand when loading)
        chords_json   
        ] #may need to add custom tuning still :(
    

    with open(filename, 'w', newline='') as csvfile:
        csv_writer = csv.writer(csvfile, delimiter = ' ')

        csv_writer.writerow(topLine)
        csv_writer.writerows(tab.data)

def loadCSV(tab, filename):
    if not os.path.exists(filename):
        print(f"FileNotFoundError: Couldn't find file: {filename}")
        return False
    
    try:
        # read header line
        with open(filename, 'r', newline='') as f:
            reader = csv.reader(f, delimiter=' ')
            try:
                header = next(reader)   # first line
            except StopIteration:
                raise ValueError("Input file is empty")
        
        #header basic sanity check
        if len(header) < 3:
            raise ValueError("Header line missing required metadata (strings/capo/tuning)")
        
        # parse metadata
        try:
            num_strings = int(header[0])
            tab.data = tab.createCopy() #doing this to mkae it update data structure to the right number of strings before loading data
            capo = int(header[1])
        except ValueError:
            raise ValueError("Header numeric fields (strings or capo) are invalid")
        
        # parse chords JSON if present
        user_chords = {}
        if len(header) >= 4 and header[3].strip() != "": #LOOK INTO THIS MORE!
            try:
                user_chords = json.loads(header[3])
            except json.JSONDecodeError as e:
                raise ValueError(f"Header chord JSON is invalid: {e}")
        
        # load tab the matrix after first line

        tab_data = np.loadtxt(filename, delimiter=' ', dtype=float, skiprows=1)
        
        # error cheking
        if tab_data.size == 0:
            raise ValueError("Input file has no tab data")
        
        if tab_data.ndim != 2:
            raise ValueError("Input file doesn't have a 2D numeric table for the tab")
        
        if np.isnan(tab_data).any():
            raise ValueError("Input file contains NaN (non-numeric) values in the tab data")
        
        rows, cols = tab_data.shape
        
        
        num_strings = rows
        
        # update tab data
        tuning_list = header[2].split('/')  #[]"E","A","D","G","B","E"]
        tab.strings = num_strings
        tab.setTuning(tuning_list)
        tab.capo = capo
        #tab.tuning = tuning
        presets.user_chords = user_chords
        
        tab.length = cols
        tab.data = tab_data
        
        print("File loaded successfully")
        return {
            "num_strings": num_strings,
            "capo": capo,
            "tuning": tuning_list,
            "user_chords": user_chords
        }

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
    """This function exports the tab into a pdf file that is easy to view
      and can be printed for offline use
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Courier", size=12)
    # turned off auto page breaks so measure isn't split between pages anymore
    pdf.set_auto_page_break(auto=False)
    tab_lines = [] 
    index = 0

    notes_per_line = 23
    min_positions = 23

    # find the rightmost note position
    max_pos = 0
    for string in range(tab.strings):
        for pos in range(tab.length):
            if tab.data[string, pos] >= 0:
                max_pos = max(max_pos, pos)
    
    if max_pos > 0:
        max_pos = max_pos + 5
    
    max_pos = max(max_pos, min_positions)
    max_pos = min(max_pos, tab.length)  
    

    # write header
    tab_lines.append("=" * 70)
    tab_lines.append("Guitar Tab")
    tab_lines.append("=" * 70)
    
    # Write capo information if capo is used
    if tab.capo > 0:
        tab_lines.append(f"Capo: {tab.capo}")
    tab_lines.append("") 
        
    # Decide measures per page based on string count (this fixes the page break issue we had)
    if tab.strings == 6:
        measures_per_page = 6
    elif tab.strings == 7:
        measures_per_page = 5
    elif tab.strings == 8:
        measures_per_page = 4
    else:
        measures_per_page = 6  

    first_page = True

    #Split into chunks
    start_pos = 0
    chunk_number = 1
    measures_on_page = 0
        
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
                    if note >= 100 and note < 106:
                        value = note % 100
                        line += "-" + presets.symbols[int(value)][1] + "-"
                    elif note < 10:
                        line += f"-{note}-"
                    else:
                        line += f"{note}-"
                else:
                    line += "---"
            
            # Close the line
            line += "|"
            tab_lines.append(line)
        
        # Add blank line between chunks
        tab_lines.append("")
        start_pos = end_pos
        chunk_number += 1

        #track measures per page and insert manual page break when needed
        measures_on_page += 1
        if measures_on_page >= measures_per_page and start_pos < max_pos:
            tab_lines.append("__PAGE_BREAK__")
            measures_on_page = 0
        
        # After the first page of an 8-string tab, write 1 extra measure sso space isnt wasted
        if tab.strings == 8 and first_page:
            measures_per_page += 1    # increase from 4 to 5
            first_page = False

    for line in tab_lines:
        if line is None:
            continue
        if line == "__PAGE_BREAK__":
            pdf.add_page()
            continue
        pdf.cell(0, pdf.font_size * 1.2, txt=line, ln=1)

    pdf.output(filename)




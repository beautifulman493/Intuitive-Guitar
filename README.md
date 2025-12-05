## Unit Tests
From the repository root, run:
`python -m unittest discover -s tests`

Every '.' is a passed test, and if it says "OK" then every test passed.

## Acceptance Tests
This is a general tab making use case:

**User wants to resize window to be larger**
* Action: expand window (just like any other application)
* Expected Outcome: Widgets spread out, and number of cells per line adapt to the new window size

**User wants to edit some tuning related options**
* Action: click on “tuning” button
* Expected Outcome: Tuning modal window opens

**User wants to change number of strings since they have a 7 string guitar**
* Action: Click on strings dropdown and change to 7
* Expected Outcome: Tab changes to now have 7 strings

**The user wants to change their tuning**
* Action: Click on tuning dropdown, and change to “Drop G#”
* Expected Outcome: Tuning labels change to reflect the new tuning

**The user is done with these settings, so wants to close the modal**
* Action: Click on the “Close” button (x works too)
* Expected Outcome: Modal window closes

**The user wants to reuse a chord many times for their song, so they want to make a preset chord**
* Action: Edit the bottom three strings of any vertical line to all be fretted as 5. To do this, click on the lowest cell then type in “5”. Do this for the cell directly above it, and then above it again. Next, make sure your selected cell is any single cell on the line with the chord. Click on the “Create Chord” button. A modal window will appear, now type in your desired name. Finally, click the “Save Current Chord” button.
* Expected Outcome: The chord will be added to the insert chord dropdown

**The user wants to place their new chord around.**
* Action: Select different cells, then click the “Insert Chord” button while the chord you made is selected within the chord dropdown. (It should be automatically, but if you had other chords you would have to select the correct one)
* Expected Outcome: The user can place chords wherever they want, and the previously saved chord will be placed as expected

**The user wants to place some single notes where they like**
* Action: Select different cells, then type in a number from 0-99 (most guitars have 20-24, however we allow 2 digits for user freedom)
* Expected Outcome: the cells will change to reflect the number typed in

**The user wants to add some symbols such as bends and slides**
* Action: Select different cells, then either use the symbol buttons at the top, or type in one of those keys (b,h,p,/,\,~)
* Expected Outcome: The symbol is added to the cells, similarly to the fretted notes

**The user wants to undo some of their actions**
* Action: Undo and redo by either using the buttons at the top right, or using Ctrl+Z and Ctrl+Y
* Expected Outcome: The user can undo and redo their actions as expected

**The user doesn’t like a segment of their song, so they want to delete it altogether**
* Action: Drag to box select some cells, then press del (or you can navigate through the edit menu to get a button)
* Expected Outcome: All selected cells will be deleted

**The user wants to add an open chord at the end of their song**
* Action: Somewhere after the rest of the previously placed notes, drag to box select a vertical slice (should be a 1x7 vertical box). Next type in “0”.
* Expected Outcome: 0 will be fretted for all of the selected cells

**The user is done for now, so they want to save**
* Action: Click on the “file” button at the top right, then click on save. Save using dialog like any other program.
* Expected Outcome: All of the user’s progress will be saved as expected.

***RESTART THE PROGRAM OR OTHERWISE CLEAR EVERYTHING FOR THE SAKE OF THE TEST***

**The user is back and wants to load their progress**
* Action: Navigate to and click on open through the file menu. Select and open the file that was previously saved.
* Expected Outcome: The user’s progress will be restored (tab, tuning, chords, etc.)

**The user decides they want to change their tuning, but they don’t want to change the actual notes that are played**
* Action: Open the tuning setting menu like before, and select “Drop G” under the transpose dropdown. Click on the “transpose” button to confirm.
* Expected Outcome: All of the notes will shift up to reflect the new tuning. Additionally, the tuning labels will reflect the new tuning.

**The user is done with their song, and wants to export to pdf format**
* Action: Navigate through the file menu and select “export to pdf”. Save the file through file dialog.
* Expected Outcome: A pdf will be saved corresponding to the tab the user made
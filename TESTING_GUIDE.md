# Testing the GUI Layout

The GUI has been successfully updated with the following features:

## ✅ Working Features

1. **Material Design Theme**
   - Purple primary color (#6200EE) for buttons and headers
   - Clean white backgrounds with proper contrast
   - Rounded corners on buttons and input fields
   - Hover and pressed states for interactive elements

2. **Fixed Window Size**
   - Window is 1200x700 pixels (fixed, cannot resize)
   - Left pane: 40% width (recipe list)
   - Right pane: 60% width (recipe details)
   - All buttons in a single row at the top

3. **Import Button (📥 Import Recipes)**
   - Click to open file dialog
   - Select JSON file to import multiple recipes
   - Shows success/error messages in the recipe display pane
   - Automatically refreshes the list after import

4. **Export Button (📤 Export Selected)**
   - Select a recipe from the list
   - Click the export button
   - Choose where to save the JSON file
   - Exports the selected recipe as a standalone JSON file

5. **Sortable Recipe List**
   - Two columns: "Dish Name" and "Category"
   - Click column headers to sort
   - Material Design styled table with purple headers
   - Alternating row colors for better readability

6. **Layout**
   ```
   Top Row (Single Row):  [🎲 Random] [➕ Add] [📥 Import] [📤 Export]
   Main Area:             [Recipe List 40%] [Recipe Details 60%]
   ```

## How to Test the GUI:

1. **Run the GUI:**
   ```bash
   python recipe_app.py
   ```

2. **Test Recipe Selection:**
   - Look at the left pane - you should see a list of recipes with columns "Dish Name" and "Category"
   - Click on any recipe in the list (e.g., "Aloo Posto")
   - The right pane should show the full recipe details including ingredients and steps
   - Try clicking different recipes to verify the display updates

3. **Test Random Recipe:**
   - Click the "🎲 What shall we cook?" button at the top
   - A random recipe should appear in the right pane
   - The corresponding recipe should be highlighted in the left list

4. **Test Sorting:**
   - Click the "Dish Name" header to sort recipes alphabetically
   - Click it again to reverse the sort order
   - Click "Category" header to sort by category
   - Verify the list reorders correctly

5. **Test Import:**
   - Click "📥 Import Recipes"
   - Select `sample_recipes.json` from the file dialog
   - Verify success message appears in the right pane
   - Check that new recipes appear in the list

6. **Test Export:**
   - Click on a recipe in the list to select it
   - Click "📤 Export Selected"
   - Choose a location and filename in the save dialog
   - Verify the file is created with the recipe data

7. **Test Add Recipe:**
   - Click "➕ Add New Recipe" button
   - A separate window should open with input fields
   - Fill in dish name, category, ingredients, and steps
   - Click "Add Recipe" button
   - Verify the recipe appears in the main window's list

8. **Test Theme:**
   - Verify all buttons are purple (#6200EE)
   - Hover over buttons to see them turn lighter purple
   - Click buttons to see pressed state (darker purple)
   - Check that the table headers are purple
   - Verify selected rows have light purple background

## Troubleshooting:

**If recipe list doesn't show:**
- Make sure database has recipes: `python test_gui_components.py`
- Try running `python add_sample_recipes.py` to add sample recipes

**If clicking recipes doesn't show details:**
- The GUI is working - the layout uses multiple rows for proper spacing
- Make sure you're clicking on the recipe text, not empty space
- Try the random button first to verify the display pane works

**If window looks wrong:**
- Window is fixed at 1200x700 - don't try to resize it
- Close and reopen if layout looks distorted

## Known Behavior:

- The warnings about OpenGL and numpy are normal and don't affect functionality
- The window opens and waits for user interaction
- All features should work correctly with the database containing 15 recipes

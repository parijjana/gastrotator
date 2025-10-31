# Recipe Manager App

A Python recipe management application that works in both GUI and terminal modes.

## Features

- ✅ SQLite database for persistent storage
- ✅ Add recipes with dish name, category, ingredients, and steps
- ✅ Random recipe picker ("What shall we cook?")
- ✅ List all recipes
- ✅ **Import recipes from JSON files**
- ✅ **Export recipes to JSON files**
- ✅ **Import recipes from YouTube videos and Shorts using AI** 🆕
- ✅ **Track YouTube video title, channel name, and URL** 🆕
- ✅ **Automatic calorie tracking with AI** 🔥 **NEW!**
- ✅ **Navigate and browse recipes with detailed view**
- ✅ **Advanced search with negations** 🔍
- ✅ **Delete recipes with confirmation**
- ✅ Works in both GUI and terminal modes

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### GUI Mode (Desktop/Browser)

```bash
python recipe_app.py
```

**GUI Features:**
- **Modern Material Design theme** with Android-inspired color scheme
- **Two-pane layout:**
  - **Left pane:** 
    - 🎲 "What shall we cook?" button (random recipe selector)
    - ➕ "Add New Recipe" button (opens separate form)
    - 📥 "Import Recipes" button (import from JSON file)
    - 📺 "Import from YouTube" button (import recipe from video using AI) 🆕
    - 📤 "Export Selected" button (export selected recipe to JSON)
    - Sortable recipe list with headers (click headers to sort by Dish Name or Category)
  - **Right pane:** Currently selected recipe with full details (ingredients and steps)
- **Recipe navigation:** Click any recipe in the list to view its details
- **Random selection:** Click "What shall we cook?" to get a random recipe suggestion
- **Add recipes:** Click "➕ Add New Recipe" button to open a separate form window
- **Import/Export:** Import multiple recipes or export individual recipes in JSON format
- **YouTube Import:** Extract recipes from cooking videos using AI (requires Google API key - FREE!)
- **Sortable list:** Click column headers to sort recipes by name or category

### Terminal Mode (CLI)

```bash
python recipe_app.py -t
```

or

```bash
python recipe_app.py --terminal
```

Note: If PyForms is not installed, the app will automatically run in terminal mode.

### YouTube Import (CLI Parameter) 🆕

Import recipes directly from YouTube without entering interactive mode:

```bash
python recipe_app.py -y "YOUTUBE_URL"
```

or

```bash
python recipe_app.py --youtube "YOUTUBE_URL"
```

**Example:**
```bash
# Regular YouTube video
python recipe_app.py -y "https://www.youtube.com/watch?v=6XlMguO9r-M"

# YouTube Short
python recipe_app.py -y "https://www.youtube.com/shorts/ABC123XYZ"
```

**Features:**
- ✅ Direct import without interaction
- ✅ Exit codes for automation (0=success, 1=failure)
- ✅ Perfect for batch processing
- ✅ Same logging as interactive mode

See `README_YOUTUBE_CLI.md` for detailed documentation on scripting and automation.

## Terminal Mode Menu

1. 🎲 What shall we cook? (Random recipe)
2. ➕ Add new recipe
3. 📋 List all recipes (with navigation to view details)
4. 📤 Export recipes to JSON
5. 📥 Import recipes from JSON
6. 📺 Import recipe from YouTube 🆕
7. ❌ Exit

### Recipe Navigation

When viewing the recipe list (option 3):
- Enter a recipe number to view its full details (ingredients and steps)
- Press Enter without a number to return to the main menu
- When viewing a recipe:
  - Press Enter to go back to the recipe list
  - Type 'm' to return directly to the main menu

## Import/Export Recipes

### Export
Export all your recipes to a JSON file for backup or sharing:
- Select option 4 in terminal mode
- Enter a filename (or press Enter for default `recipes_export.json`)

### Import from JSON
Import recipes from a JSON file:
- Select option 5 in terminal mode
- Enter the filename of the JSON file to import
- A sample file `sample_recipes.json` is included with 3 example recipes

### Import from YouTube 🆕
Import recipes directly from YouTube cooking videos and Shorts using AI:
- Select option 6 in terminal mode (or click 📺 button in GUI)
- Enter a YouTube video URL (supports both regular videos and Shorts)
- The app will fetch captions and use Google Gemini AI to extract the recipe
- **Supported URLs:**
  - Regular videos: `https://www.youtube.com/watch?v=VIDEO_ID`
  - YouTube Shorts: `https://www.youtube.com/shorts/VIDEO_ID`
  - Short links: `https://youtu.be/VIDEO_ID`
- **Requirements:** Google API key (FREE - see `README_YOUTUBE_IMPORT.md` for setup)
- **Logging:** All extraction attempts are saved to `fromyoutube/VIDEO_ID/` folder
  - Captions, LLM responses, extracted recipes, and logs are preserved
  - See `README_YOUTUBE_LOGGING.md` for details

See `README_IMPORT_EXPORT.md` for detailed JSON format and examples.
See `README_YOUTUBE_IMPORT.md` for YouTube import setup and usage.
See `YOUTUBE_SHORTS_SUPPORT.md` for detailed information on YouTube Shorts support.

## Database

Recipes are stored in `recipes.db` (SQLite database) with the following structure:
- Dish Name
- Category
- Ingredients
- Recipe Steps
- YouTube URL, Title, and Channel (if imported from YouTube)
- **Calorie Data** (total calories and per-ingredient breakdown) 🔥 **NEW!**

### Calorie Tracking 🔥 **NEW!**

The app now automatically estimates and tracks calories for all recipes using Google's Gemini AI!

**Features:**
- ✅ Automatic calorie estimation when importing from YouTube
- ✅ On-demand calorie calculation when viewing recipes
- ✅ Per-ingredient calorie breakdown
- ✅ Persistent storage in database

**Quick Start:**
1. Set your Google API key: `export GOOGLE_API_KEY="your-key"`
2. Import a recipe from YouTube or view any existing recipe
3. Calories are automatically calculated and displayed!

**See:** `CALORIE_QUICKSTART.md` for setup guide  
**See:** `CALORIE_TRACKING.md` for detailed documentation

## Pre-loaded Recipes

The project includes scripts to add sample recipes:
- `add_sample_recipes.py` - 5 Italian vegetarian pasta dishes
- `add_bengali_recipes.py` - 6 traditional Bengali dishes
- `sample_recipes.json` - 3 recipes in JSON format for testing import

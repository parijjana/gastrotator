# Recipe Manager - Quick Start Guide

## Installation

```bash
pip install -r requirements.txt
```

## Usage Modes

The Recipe Manager supports **3 different modes** of operation:

### 1. GUI Mode (Default)

**Start the app:**
```bash
python recipe_app.py
```

**Features:**
- Full graphical interface
- Two-pane layout
- Click-based navigation
- Modern Material Design theme
- All features available

**Best for:** Regular interactive use, browsing recipes

---

### 2. Terminal Mode (Interactive CLI)

**Start the app:**
```bash
python recipe_app.py -t
```
or
```bash
python recipe_app.py --terminal
```

**Features:**
- Text-based menu interface
- All features available
- Can perform multiple operations
- Browse and navigate recipes

**Menu:**
```
1. 🎲 What shall we cook? (Random recipe)
2. ➕ Add new recipe
3. 📋 List all recipes
4. 📤 Export recipes to JSON
5. 📥 Import recipes from JSON
6. 📺 Import recipe from YouTube
7. ❌ Exit
```

**Best for:** Remote servers, SSH sessions, keyboard-only use

---

### 3. YouTube CLI Mode (Non-Interactive)

**Import from YouTube directly:**
```bash
python recipe_app.py -y "YOUTUBE_URL"
```
or
```bash
python recipe_app.py --youtube "YOUTUBE_URL"
```

**Example:**
```bash
python recipe_app.py -y "https://www.youtube.com/watch?v=6XlMguO9r-M"
```

**Features:**
- Single command execution
- No interaction required
- Exit codes (0=success, 1=failure)
- Perfect for automation

**Best for:** Scripting, batch imports, automation

---

## Command Line Reference

| Command | Mode | Description |
|---------|------|-------------|
| `python recipe_app.py` | GUI | Launch graphical interface |
| `python recipe_app.py -t` | Terminal | Interactive terminal menu |
| `python recipe_app.py -y "URL"` | CLI | Import from YouTube and exit |
| `python recipe_app.py --help` | - | Show help and exit |

---

## Common Tasks

### Add a Recipe Manually

**GUI Mode:**
1. Click "➕ Add New Recipe"
2. Fill in dish name, category, ingredients, steps
3. Click "Add Recipe"

**Terminal Mode:**
1. Run `python recipe_app.py -t`
2. Select option 2
3. Follow prompts

---

### Get Random Recipe Suggestion

**GUI Mode:**
1. Click "🎲 What shall we cook?"
2. Recipe appears in right pane

**Terminal Mode:**
1. Run `python recipe_app.py -t`
2. Select option 1

---

### Import from YouTube

**GUI Mode:**
1. Click "📺 Import from YouTube"
2. Enter YouTube URL
3. Wait for processing

**Terminal Mode (Interactive):**
1. Run `python recipe_app.py -t`
2. Select option 6
3. Enter YouTube URL

**CLI Mode (Direct):**
```bash
python recipe_app.py -y "https://youtube.com/watch?v=VIDEO_ID"
```

---

### Import/Export Recipes (JSON)

**Export all recipes:**
```bash
python recipe_app.py -t
# Select option 4
# Enter filename (or press Enter for default)
```

**Import from file:**
```bash
python recipe_app.py -t
# Select option 5
# Enter filename (e.g., sample_recipes.json)
```

---

## Batch Import from YouTube

### Using Shell Script (Linux/Mac)

```bash
#!/bin/bash
# import_recipes.sh

VIDEOS=(
    "https://youtube.com/watch?v=VIDEO1"
    "https://youtube.com/watch?v=VIDEO2"
    "https://youtube.com/watch?v=VIDEO3"
)

for url in "${VIDEOS[@]}"; do
    echo "Importing: $url"
    python recipe_app.py -y "$url"
    if [ $? -eq 0 ]; then
        echo "✅ Success"
    else
        echo "❌ Failed"
    fi
    echo "---"
done
```

Run it:
```bash
chmod +x import_recipes.sh
./import_recipes.sh
```

### Using PowerShell (Windows)

```powershell
# import_recipes.ps1

$videos = @(
    "https://youtube.com/watch?v=VIDEO1",
    "https://youtube.com/watch?v=VIDEO2",
    "https://youtube.com/watch?v=VIDEO3"
)

foreach ($url in $videos) {
    Write-Host "Importing: $url"
    python recipe_app.py -y $url
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Success" -ForegroundColor Green
    } else {
        Write-Host "❌ Failed" -ForegroundColor Red
    }
    Write-Host "---"
}
```

Run it:
```powershell
.\import_recipes.ps1
```

### From File (One URL per line)

**Create `urls.txt`:**
```
https://youtube.com/watch?v=VIDEO1
https://youtube.com/watch?v=VIDEO2
https://youtube.com/watch?v=VIDEO3
```

**Linux/Mac:**
```bash
while read url; do
    python recipe_app.py -y "$url"
done < urls.txt
```

**Windows (PowerShell):**
```powershell
Get-Content urls.txt | ForEach-Object {
    python recipe_app.py -y $_
}
```

---

## YouTube Import Requirements

### 1. Install Dependencies

```bash
pip install youtube-transcript-api google-generativeai
```

### 2. Get FREE Google API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key

### 3. Set Environment Variable

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY = "your-api-key-here"
```

**Windows (CMD):**
```cmd
set GEMINI_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY=your-api-key-here
```

**Permanent (add to profile):**
- Windows: System Properties → Environment Variables
- Linux/Mac: Add to `~/.bashrc` or `~/.zshrc`

---

## Exit Codes (CLI Mode)

When using `-y` flag:
- **0** = Recipe imported successfully
- **1** = Import failed

**Example usage:**
```bash
python recipe_app.py -y "URL"
if [ $? -eq 0 ]; then
    echo "Success!"
fi
```

---

## Logging

All YouTube imports are logged to:
```
fromyoutube/VIDEO_ID/
├── captions_TIMESTAMP.txt       # Video transcript
├── llm_response_TIMESTAMP.txt   # AI response
├── recipe_TIMESTAMP.json        # Extracted recipe (if successful)
└── extraction_log_TIMESTAMP.txt # Status and metadata
```

---

## Troubleshooting

### "PyForms not installed"
- This is fine! The app will use terminal mode
- To install GUI: `pip install pyforms-gui`

### "GEMINI_API_KEY not set"
- Set the environment variable (see YouTube Requirements above)
- Only needed for YouTube import feature

### "Error fetching captions"
- Video might not have captions/transcript
- Try a different video

### "Error parsing LLM response"
- Check `fromyoutube/VIDEO_ID/llm_response_*.txt` for details
- The AI might not have found a clear recipe in the video

---

## Documentation

- **README.md** - Main documentation
- **README_YOUTUBE_IMPORT.md** - YouTube import setup guide
- **README_YOUTUBE_CLI.md** - CLI parameter and automation guide
- **README_IMPORT_EXPORT.md** - JSON import/export guide
- **TESTING_GUIDE.md** - Testing instructions

---

## Quick Examples

**Start GUI:**
```bash
python recipe_app.py
```

**Start terminal menu:**
```bash
python recipe_app.py -t
```

**Import from YouTube (direct):**
```bash
python recipe_app.py -y "https://youtube.com/watch?v=VIDEO_ID"
```

**Get help:**
```bash
python recipe_app.py --help
```

---

## Features at a Glance

✅ SQLite database storage
✅ Add recipes manually
✅ Random recipe picker
✅ Browse all recipes
✅ Search and sort recipes
✅ Import/export JSON
✅ Import from YouTube with AI
✅ GUI and CLI modes
✅ Automation-friendly
✅ Complete logging
✅ Modern UI design

---

**Ready to get started?** Just run `python recipe_app.py` and explore! 🍳

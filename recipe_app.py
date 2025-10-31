import sqlite3
import random
import sys
import json
import re
import os
import argparse
from datetime import datetime
from pathlib import Path

# Database file
DB_FILE = "recipes.db"

def init_db():
    """Initialize the SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dish_name TEXT UNIQUE NOT NULL,
            category TEXT,
            ingredients TEXT NOT NULL,
            recipe TEXT NOT NULL,
            youtube_url TEXT,
            youtube_title TEXT,
            youtube_channel TEXT
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS calories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipe_id INTEGER NOT NULL,
            total_calories INTEGER,
            ingredient_calories TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
            UNIQUE(recipe_id)
        )
    ''')
    conn.commit()
    conn.close()

def load_recipes():
    """Load all recipes from SQLite database"""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT r.dish_name, r.category, r.ingredients, r.recipe, r.youtube_url, r.youtube_title, r.youtube_channel,
               c.total_calories, c.ingredient_calories
        FROM recipes r
        LEFT JOIN calories c ON r.id = c.recipe_id
    ''')
    rows = cursor.fetchall()
    conn.close()

    recipes = {}
    for row in rows:
        recipes[row[0]] = {
            "category": row[1],
            "ingredients": row[2],
            "recipe": row[3],
            "youtube_url": row[4] if len(row) > 4 else None,
            "youtube_title": row[5] if len(row) > 5 else None,
            "youtube_channel": row[6] if len(row) > 6 else None,
            "total_calories": row[7] if len(row) > 7 else None,
            "ingredient_calories": row[8] if len(row) > 8 else None
        }
    return recipes

def save_recipe(dish_name, category, ingredients, recipe_steps, youtube_url=None, youtube_title=None, youtube_channel=None):
    """Save a single recipe to SQLite database"""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO recipes (dish_name, category, ingredients, recipe, youtube_url, youtube_title, youtube_channel)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (dish_name, category, ingredients, recipe_steps, youtube_url, youtube_title, youtube_channel))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        conn.close()
        return False

def delete_recipe(dish_name):
    """Delete a recipe from the database (keeps YouTube download folders if present)"""
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute('DELETE FROM recipes WHERE dish_name = ?', (dish_name,))
        conn.commit()
        deleted_count = cursor.rowcount
        conn.close()
        return deleted_count > 0
    except sqlite3.Error as e:
        conn.close()
        return False

def search_recipes(search_term):
    """Search recipes by name, ingredients, or recipe steps
    Supports negations like "no cabbage" or "no deep fry"
    Supports calorie filtering: "less than 2000 calories", "under 1500", "more than 500", "between 1000 and 2000"
    Returns a dictionary of matching recipes
    """
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Parse search term for negations (words starting with "no ") and calorie filters
    search_parts = search_term.lower().split()
    positive_terms = []
    negative_terms = []
    calorie_min = None
    calorie_max = None
    
    i = 0
    while i < len(search_parts):
        if search_parts[i] == "no" and i + 1 < len(search_parts):
            # Negation: "no X"
            negative_terms.append(search_parts[i + 1])
            i += 2
        elif search_parts[i] in ["less", "under", "below"] and i + 1 < len(search_parts):
            # Less than: "less than X", "under X", "below X"
            try:
                # Skip "than" if present
                next_idx = i + 1
                if search_parts[next_idx] == "than" and i + 2 < len(search_parts):
                    next_idx = i + 2
                calorie_max = int(search_parts[next_idx])
                i = next_idx + 1
                # Skip "calories" or "calorie" if present
                if i < len(search_parts) and search_parts[i] in ["calories", "calorie"]:
                    i += 1
            except ValueError:
                positive_terms.append(search_parts[i])
                i += 1
        elif search_parts[i] in ["more", "greater", "above", "over"] and i + 1 < len(search_parts):
            # More than: "more than X", "greater than X", "above X", "over X"
            try:
                # Skip "than" if present
                next_idx = i + 1
                if search_parts[next_idx] == "than" and i + 2 < len(search_parts):
                    next_idx = i + 2
                calorie_min = int(search_parts[next_idx])
                i = next_idx + 1
                # Skip "calories" or "calorie" if present
                if i < len(search_parts) and search_parts[i] in ["calories", "calorie"]:
                    i += 1
            except ValueError:
                positive_terms.append(search_parts[i])
                i += 1
        elif search_parts[i] == "between" and i + 3 < len(search_parts):
            # Between: "between X and Y"
            try:
                calorie_min = int(search_parts[i + 1])
                # Skip "and"
                if search_parts[i + 2] == "and":
                    calorie_max = int(search_parts[i + 3])
                    i = i + 4
                    # Skip "calories" or "calorie" if present
                    if i < len(search_parts) and search_parts[i] in ["calories", "calorie"]:
                        i += 1
                else:
                    positive_terms.append(search_parts[i])
                    i += 1
            except ValueError:
                positive_terms.append(search_parts[i])
                i += 1
        elif search_parts[i].isdigit() and i + 1 < len(search_parts) and search_parts[i + 1] in ["calories", "calorie"]:
            # Direct number: "2000 calories"
            try:
                calorie_max = int(search_parts[i])
                i += 2
            except ValueError:
                positive_terms.append(search_parts[i])
                i += 1
        elif search_parts[i] not in ["calories", "calorie", "than", "and"]:
            # Regular search term
            positive_terms.append(search_parts[i])
            i += 1
        else:
            i += 1
    
    # Build positive search query
    if positive_terms:
        positive_search = " ".join(positive_terms)
        search_pattern = f"%{positive_search}%"
        cursor.execute('''
            SELECT r.dish_name, r.category, r.ingredients, r.recipe, r.youtube_url, r.youtube_title, r.youtube_channel,
                   c.total_calories, c.ingredient_calories
            FROM recipes r
            LEFT JOIN calories c ON r.id = c.recipe_id
            WHERE r.dish_name LIKE ? OR r.ingredients LIKE ? OR r.recipe LIKE ?
        ''', (search_pattern, search_pattern, search_pattern))
    else:
        # No positive terms, get all recipes
        cursor.execute('''
            SELECT r.dish_name, r.category, r.ingredients, r.recipe, r.youtube_url, r.youtube_title, r.youtube_channel,
                   c.total_calories, c.ingredient_calories
            FROM recipes r
            LEFT JOIN calories c ON r.id = c.recipe_id
        ''')

    rows = cursor.fetchall()
    conn.close()

    recipes = {}
    for row in rows:
        # Apply negative filters
        dish_name = row[0]
        ingredients = row[2].lower()
        recipe_steps = row[3].lower()
        total_calories = row[7]
        
        # Check if any negative term matches
        exclude = False
        for neg_term in negative_terms:
            if neg_term in dish_name.lower() or neg_term in ingredients or neg_term in recipe_steps:
                exclude = True
                break
        
        # Apply calorie filters
        if not exclude and (calorie_min is not None or calorie_max is not None):
            # Skip recipes without calorie information if calorie filter is active
            if total_calories is None:
                exclude = True
            else:
                if calorie_min is not None and total_calories < calorie_min:
                    exclude = True
                if calorie_max is not None and total_calories > calorie_max:
                    exclude = True
        
        if not exclude:
            recipes[row[0]] = {
                "category": row[1],
                "ingredients": row[2],
                "recipe": row[3],
                "youtube_url": row[4] if len(row) > 4 else None,
                "youtube_title": row[5] if len(row) > 5 else None,
                "youtube_channel": row[6] if len(row) > 6 else None,
                "total_calories": row[7] if len(row) > 7 else None,
                "ingredient_calories": row[8] if len(row) > 8 else None
            }
    
    return recipes

def export_recipes_to_json(filename="recipes_export.json"):
    """Export all recipes to a JSON file"""
    recipes = load_recipes()

    if not recipes:
        return False, "No recipes to export"

    # Convert to list format for JSON
    recipes_list = []
    for dish_name, data in recipes.items():
        recipes_list.append({
            "dish_name": dish_name,
            "category": data["category"],
            "ingredients": data["ingredients"],
            "recipe": data["recipe"]
        })

    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(recipes_list, f, indent=2, ensure_ascii=False)
        return True, f"Exported {len(recipes_list)} recipes to {filename}"
    except Exception as e:
        return False, f"Error exporting: {str(e)}"

def import_recipes_from_json(filename):
    """Import recipes from a JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            recipes_list = json.load(f)

        if not isinstance(recipes_list, list):
            return False, "Invalid JSON format. Expected a list of recipes."

        imported_count = 0
        for recipe in recipes_list:
            if all(key in recipe for key in ['dish_name', 'ingredients', 'recipe']):
                success = save_recipe(
                    recipe['dish_name'],
                    recipe.get('category', 'Uncategorized'),
                    recipe['ingredients'],
                    recipe['recipe']
                )
                if success:
                    imported_count += 1

        return True, f"Successfully imported {imported_count} out of {len(recipes_list)} recipes"
    except FileNotFoundError:
        return False, f"File '{filename}' not found"
    except json.JSONDecodeError:
        return False, "Invalid JSON format in file"
    except Exception as e:
        return False, f"Error importing: {str(e)}"

def extract_video_id(url):
    """Extract YouTube video ID from URL (supports regular videos and Shorts)"""
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
        r'youtube\.com\/embed\/([^&\n?#]+)',
        r'youtube\.com\/v\/([^&\n?#]+)',
        r'youtube\.com\/shorts\/([^&\n?#]+)'
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def fetch_youtube_captions(video_id):
    """Fetch captions from YouTube video using youtube-transcript-api"""
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        # Get the transcript - create instance and call fetch()
        api = YouTubeTranscriptApi()
        transcript_data = api.fetch(video_id)

        # Extract text from transcript snippets
        full_text = ' '.join([snippet.text for snippet in transcript_data.snippets])
        return True, full_text
    except ImportError:
        return False, "youtube-transcript-api not installed. Install with: pip install youtube-transcript-api"
    except Exception as e:
        return False, f"Error fetching captions: {str(e)}"

def fetch_youtube_metadata(video_id):
    """Fetch the title and channel name of a YouTube video
    
    Returns: (success: bool, result: dict or str)
    If successful, result is {"title": "...", "channel": "..."}
    """
    # Try multiple methods to get metadata
    
    # Method 1: Try yt-dlp (most reliable)
    try:
        import yt_dlp
        
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
        
        url = f"https://www.youtube.com/watch?v={video_id}"
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', f"YouTube Video {video_id}")
            channel = info.get('uploader', info.get('channel', 'Unknown Channel'))
            return True, {"title": title, "channel": channel}
    except ImportError:
        pass  # yt-dlp not installed, try next method
    except Exception as e:
        pass  # Failed with yt-dlp, try next method
    
    # Method 2: Try pytube
    try:
        from pytube import YouTube
        
        yt = YouTube(f"https://www.youtube.com/watch?v={video_id}")
        return True, {"title": yt.title, "channel": yt.author}
    except ImportError:
        pass  # pytube not installed, try next method
    except Exception as e:
        pass  # Failed with pytube, try next method
    
    # Method 3: Try requests + BeautifulSoup (web scraping fallback)
    try:
        import requests
        from bs4 import BeautifulSoup
        
        url = f"https://www.youtube.com/watch?v={video_id}"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title_tag = soup.find('meta', property='og:title')
        title = title_tag['content'] if title_tag else f"YouTube Video {video_id}"
        
        # Try to find channel name from various possible locations
        channel = "Unknown Channel"
        
        # Try itemprop="name"
        link_tag = soup.find('link', itemprop='name')
        if link_tag and link_tag.get('content'):
            channel = link_tag['content']
        else:
            # Try meta tag with property
            channel_tag = soup.find('meta', property='og:video:tag')
            if channel_tag and channel_tag.get('content'):
                channel = channel_tag['content']
        
        return True, {"title": title, "channel": channel}
    except ImportError:
        pass  # requests or BeautifulSoup not installed
    except Exception as e:
        pass  # Failed with web scraping
    
    # All methods failed, return defaults
    return True, {"title": f"YouTube Video {video_id}", "channel": "Unknown Channel"}

def fetch_youtube_title(video_id):
    """Fetch the title of a YouTube video (kept for backward compatibility)"""
    success, result = fetch_youtube_metadata(video_id)
    if success and isinstance(result, dict):
        return True, result["title"]
    return True, f"YouTube Video {video_id}"

def check_youtube_url_imported(url):
    """Check if a YouTube URL has been imported before
    
    Returns: (found: bool, recipes: list of dicts)
    """
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT dish_name, category, ingredients, recipe, youtube_title, youtube_channel FROM recipes WHERE youtube_url = ?', (url,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        return False, []
    
    recipes = []
    for row in rows:
        recipes.append({
            "dish_name": row[0],
            "category": row[1],
            "ingredients": row[2],
            "recipe": row[3],
            "youtube_title": row[4],
            "youtube_channel": row[5] if len(row) > 5 else None
        })
    
    return True, recipes

def estimate_calories(dish_name, ingredients, recipe_steps):
    """Estimate calorie counts for a recipe using LLM (Google Gemini)
    
    Args:
        dish_name: Name of the dish
        ingredients: String containing ingredients (one per line)
        recipe_steps: String containing recipe steps
    
    Returns:
        (success: bool, result: dict or str)
        If successful, result is {"total_calories": int, "ingredient_calories": str}
        ingredient_calories is a formatted string with calorie breakdown per ingredient
    """
    try:
        import google.generativeai as genai
        import os

        # Get API key from environment variable
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            return False, "GOOGLE_API_KEY environment variable not set"

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = f"""Estimate the calorie content for the following recipe.

Dish Name: {dish_name}

Ingredients:
{ingredients}

Recipe Steps:
{recipe_steps}

Please provide:
1. Estimated calories for EACH ingredient (be specific about quantities if mentioned)
2. Total estimated calories for the entire dish

Return ONLY a JSON object with this structure:
{{
  "total_calories": <total calories as integer>,
  "ingredient_calories": "<formatted string with one ingredient per line, each showing calories>"
}}

Example format for ingredient_calories:
"200g pasta - 300 kcal\\n2 tbsp olive oil - 240 kcal\\n100g tomatoes - 18 kcal"

Be realistic and accurate with your estimates. If quantities aren't specified, use reasonable serving sizes.
Return ONLY the JSON object, no additional text."""

        response = model.generate_content(prompt)
        result_text = response.text.strip()

        # Remove markdown code blocks if present
        result_text = re.sub(r'```json\s*', '', result_text)
        result_text = re.sub(r'```\s*$', '', result_text)
        result_text = result_text.strip()

        calorie_data = json.loads(result_text)

        # Validate required fields
        if not all(key in calorie_data for key in ['total_calories', 'ingredient_calories']):
            return False, "LLM response missing required calorie fields"

        # Ensure total_calories is an integer
        try:
            calorie_data['total_calories'] = int(calorie_data['total_calories'])
        except (ValueError, TypeError):
            return False, "Invalid total_calories value from LLM"

        return True, calorie_data

    except ImportError:
        return False, "google-generativeai package not installed"
    except json.JSONDecodeError as e:
        return False, f"Error parsing LLM response as JSON: {str(e)}"
    except Exception as e:
        return False, f"Error calling LLM for calorie estimation: {str(e)}"

def save_calorie_data(dish_name, total_calories, ingredient_calories):
    """Save calorie data for a recipe
    
    Args:
        dish_name: Name of the dish
        total_calories: Total calories as integer
        ingredient_calories: Formatted string with calorie breakdown
    
    Returns:
        bool: True if saved successfully, False otherwise
    """
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        # Get recipe_id from dish_name
        cursor.execute('SELECT id FROM recipes WHERE dish_name = ?', (dish_name,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
        
        recipe_id = row[0]
        
        # Insert or update calorie data
        cursor.execute('''
            INSERT OR REPLACE INTO calories (recipe_id, total_calories, ingredient_calories)
            VALUES (?, ?, ?)
        ''', (recipe_id, total_calories, ingredient_calories))
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        conn.close()
        return False

def get_calorie_data(dish_name):
    """Get calorie data for a recipe
    
    Args:
        dish_name: Name of the dish
    
    Returns:
        dict or None: {"total_calories": int, "ingredient_calories": str, "created_at": str} or None if not found
    """
    init_db()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT c.total_calories, c.ingredient_calories, c.created_at
            FROM calories c
            JOIN recipes r ON c.recipe_id = r.id
            WHERE r.dish_name = ?
        ''', (dish_name,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "total_calories": row[0],
                "ingredient_calories": row[1],
                "created_at": row[2]
            }
        return None
    except sqlite3.Error as e:
        conn.close()
        return None

def extract_recipe_from_text(text, video_title=""):
    """Extract recipe(s) from text using LLM (Google Gemini)
    Returns: (success: bool, result: dict or str)
    If successful, result is a dict with either:
      - Single recipe: {"dish_name": "...", "category": "...", "ingredients": "...", "recipe": "..."}
      - Multiple recipes: {"recipes": [recipe1, recipe2, ...]}
    """
    try:
        import google.generativeai as genai
        import os

        # Get API key from environment variable
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            return False, "GOOGLE_API_KEY environment variable not set"

        genai.configure(api_key=api_key)
        # Use gemini-1.5-flash instead of deprecated gemini-pro
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = f"""Extract recipe(s) from the following YouTube video transcript.
The video title is: "{video_title}"

Transcript:
{text[:4000]}

IMPORTANT: If the video contains MULTIPLE recipes, extract ALL of them.

For a SINGLE recipe, return this JSON structure:
{{
  "dish_name": "Name of the dish",
  "category": "Category (e.g., Italian, Indian, Dessert, etc.)",
  "ingredients": "List of ingredients, one per line (as a single STRING with newlines, NOT an array)",
  "recipe": "Step-by-step cooking instructions (as a single STRING with newlines, NOT an array)"
}}

For MULTIPLE recipes, return this JSON structure:
{{
  "recipes": [
    {{
      "dish_name": "First dish name",
      "category": "Category",
      "ingredients": "ingredients as STRING with \\n separators",
      "recipe": "steps as STRING with \\n separators"
    }},
    {{
      "dish_name": "Second dish name",
      "category": "Category",
      "ingredients": "ingredients as STRING with \\n separators",
      "recipe": "steps as STRING with \\n separators"
    }}
  ]
}}

Important:
- Detect if there are multiple recipes in the video
- Format ingredients clearly as a STRING with one ingredient per line (use \\n for newlines)
- Format recipe as a STRING with numbered steps (1. 2. 3. etc.) separated by newlines (use \\n)
- DO NOT use arrays/lists for ingredients or steps - use strings with newline characters
- If the video doesn't contain a clear recipe, return an error message
- Be concise but complete

Return ONLY the JSON object, no additional text."""

        response = model.generate_content(prompt)
        result_text = response.text.strip()

        # Try to parse JSON from response
        # Remove markdown code blocks if present
        result_text = re.sub(r'```json\s*', '', result_text)
        result_text = re.sub(r'```\s*$', '', result_text)
        result_text = result_text.strip()

        recipe_data = json.loads(result_text)

        # Check if this is multi-recipe format
        if 'recipes' in recipe_data:
            # Validate each recipe in the list
            for recipe in recipe_data['recipes']:
                if not all(key in recipe for key in ['dish_name', 'ingredients', 'recipe']):
                    return False, "LLM response missing required recipe fields in multi-recipe format"
        else:
            # Single recipe format - validate required fields
            if not all(key in recipe_data for key in ['dish_name', 'ingredients', 'recipe']):
                return False, "LLM response missing required recipe fields"

        return True, recipe_data

    except ImportError:
        return False, "google-generativeai package not installed. Install with: pip install google-generativeai"
    except json.JSONDecodeError as e:
        return False, f"Error parsing LLM response as JSON: {str(e)}"
    except Exception as e:
        return False, f"Error calling LLM: {str(e)}"

def create_safe_folder_name(url):
    """Create a safe folder name from URL"""
    # Extract video ID
    video_id = extract_video_id(url)
    if video_id:
        return video_id
    
    # Fallback: sanitize the URL
    safe_name = re.sub(r'[^\w\-_]', '_', url)
    # Limit length
    return safe_name[:50]

def save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message=None):
    """Save all YouTube extraction data to a subfolder"""
    try:
        # Create main fromyoutube folder
        base_folder = Path("fromyoutube")
        base_folder.mkdir(exist_ok=True)
        
        # Create subfolder for this URL
        folder_name = create_safe_folder_name(url)
        url_folder = base_folder / folder_name
        url_folder.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 1. Save fetched captions
        captions_file = url_folder / f"captions_{timestamp}.txt"
        with open(captions_file, 'w', encoding='utf-8') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write("="*80 + "\n\n")
            f.write(captions)
        
        # 2. Save LLM response
        llm_response_file = url_folder / f"llm_response_{timestamp}.txt"
        with open(llm_response_file, 'w', encoding='utf-8') as f:
            f.write(f"URL: {url}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Model: gemini-1.5-flash\n")
            f.write("="*80 + "\n\n")
            f.write(str(llm_response))
        
        # 3. Save extracted recipe JSON (if successful)
        if status == "success" and recipe_data:
            recipe_file = url_folder / f"recipe_{timestamp}.json"
            with open(recipe_file, 'w', encoding='utf-8') as f:
                json.dump(recipe_data, f, indent=2, ensure_ascii=False)
        
        # 4. Save metadata/log file
        metadata_file = url_folder / f"extraction_log_{timestamp}.txt"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            f.write("YouTube Recipe Extraction Log\n")
            f.write("="*80 + "\n\n")
            f.write(f"URL: {url}\n")
            f.write(f"Video ID: {extract_video_id(url) or 'Unknown'}\n")
            f.write(f"Timestamp: {datetime.now().isoformat()}\n")
            f.write(f"Status: {status.upper()}\n")
            f.write(f"Folder: {url_folder}\n")
            f.write("\nFiles Created:\n")
            f.write(f"  - Captions: {captions_file.name}\n")
            f.write(f"  - LLM Response: {llm_response_file.name}\n")
            if status == "success" and recipe_data:
                f.write(f"  - Recipe JSON: recipe_{timestamp}.json\n")
                f.write(f"\nExtracted Recipe:\n")
                f.write(f"  Dish Name: {recipe_data.get('dish_name', 'N/A')}\n")
                f.write(f"  Category: {recipe_data.get('category', 'N/A')}\n")
                f.write(f"  Ingredients Count: {len(recipe_data.get('ingredients', '').splitlines())}\n")
            else:
                f.write(f"\nError Message: {error_message or 'None'}\n")
            
            f.write("\n" + "="*80 + "\n")
            f.write("End of Log\n")
        
        return True, str(url_folder)
    
    except Exception as e:
        return False, f"Error saving extraction data: {str(e)}"

def import_recipe_from_youtube(url, confirm_callback=None, reimport_callback=None):
    """Import recipe(s) from YouTube video URL
    
    Args:
        url: YouTube video URL
        confirm_callback: Optional function(recipes_list) -> list of selected recipes
                         If None, all recipes are imported without confirmation
        reimport_callback: Optional function(url, existing_recipes) -> bool
                          Returns True if user wants to re-import, False to cancel
    
    Returns:
        (success: bool, message: str)
    """
    captions = ""
    llm_response = ""
    recipe_data = None
    status = "failed"
    error_message = None
    video_title = ""
    video_channel = ""
    
    try:
        # Extract video ID
        video_id = extract_video_id(url)
        if not video_id:
            error_message = "Invalid YouTube URL"
            save_youtube_extraction_data(url, "", "", None, status, error_message)
            return False, error_message
        
        # Check if this URL has been imported before
        previously_imported, existing_recipes = check_youtube_url_imported(url)
        
        if previously_imported:
            # URL was imported before - ask user if they want to re-import
            if reimport_callback:
                # Use the reimport callback
                should_reimport = reimport_callback(url, existing_recipes)
                if not should_reimport:
                    return False, "Import cancelled - URL already imported"
            else:
                # Default CLI behavior
                print(f"\n⚠️  This YouTube URL has already been imported!")
                print(f"   Found {len(existing_recipes)} existing recipe(s):")
                for recipe in existing_recipes:
                    print(f"     - {recipe['dish_name']}")
                
                reimport = input("\nDo you want to re-import this video? (y/n): ").strip().lower()
                if reimport != 'y':
                    return False, "Import cancelled - URL already imported"
        
        # Fetch video metadata (title and channel)
        success, metadata_result = fetch_youtube_metadata(video_id)
        if success and isinstance(metadata_result, dict):
            video_title = metadata_result["title"]
            video_channel = metadata_result["channel"]
        else:
            video_title = f"YouTube Video {video_id}"
            video_channel = "Unknown Channel"
        
        # Fetch captions
        success, captions_result = fetch_youtube_captions(video_id)
        if not success:
            error_message = captions_result
            save_youtube_extraction_data(url, "", "", None, status, error_message)
            return False, error_message
        
        captions = captions_result
        
        # Extract recipe using LLM
        success, llm_result = extract_recipe_from_text(captions, video_title)
        llm_response = str(llm_result)
        
        if not success:
            error_message = llm_result
            save_youtube_extraction_data(url, captions, llm_response, None, status, error_message)
            return False, error_message
        
        recipe_data = llm_result
        
        # Determine if we have single or multiple recipes
        recipes_to_import = []
        
        if 'recipes' in recipe_data:
            # Multiple recipes found
            recipes_list = recipe_data['recipes']
            
            # If confirmation callback provided, let user select which recipes to import
            if confirm_callback:
                recipes_to_import = confirm_callback(recipes_list)
                
                # Check for navigation signals
                if recipes_to_import == 'main_menu':
                    status = "cancelled"
                    error_message = "User returned to main menu"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "main_menu"
                elif recipes_to_import == 'back':
                    status = "cancelled"
                    error_message = "User went back to previous menu"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "back"
                
                if not recipes_to_import:
                    status = "cancelled"
                    error_message = "Import cancelled by user"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "Import cancelled by user"
            else:
                # No confirmation - import all
                recipes_to_import = recipes_list
        else:
            # Single recipe
            if confirm_callback:
                # Ask for confirmation
                confirmed = confirm_callback([recipe_data])
                
                # Check for navigation signals
                if confirmed == 'main_menu':
                    status = "cancelled"
                    error_message = "User returned to main menu"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "main_menu"
                elif confirmed == 'back':
                    status = "cancelled"
                    error_message = "User went back to previous menu"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "back"
                
                if not confirmed:
                    status = "cancelled"
                    error_message = "Import cancelled by user"
                    save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
                    return False, "Import cancelled by user"
                recipes_to_import = confirmed
            else:
                recipes_to_import = [recipe_data]
        
        # Import selected recipes
        imported_count = 0
        imported_names = []
        
        for recipe in recipes_to_import:
            # Convert ingredients list to string if needed
            ingredients = recipe['ingredients']
            if isinstance(ingredients, list):
                ingredients = '\n'.join(ingredients)
            
            # Convert recipe list to string if needed
            recipe_steps = recipe['recipe']
            if isinstance(recipe_steps, list):
                recipe_steps = '\n'.join(recipe_steps)
            
            # Save recipe to database with YouTube URL, title, and channel
            db_success = save_recipe(
                recipe['dish_name'],
                recipe.get('category', 'YouTube Import'),
                ingredients,
                recipe_steps,
                youtube_url=url,
                youtube_title=video_title,
                youtube_channel=video_channel
            )
            
            if db_success:
                imported_count += 1
                imported_names.append(recipe['dish_name'])
        
        if imported_count > 0:
            status = "success"
            save_youtube_extraction_data(url, captions, llm_response, recipe_data, status)
            
            # Fetch calorie estimates for imported recipes
            print("\n⏳ Calculating calorie estimates...")
            for recipe_name in imported_names:
                # Get recipe details
                recipes = load_recipes()
                if recipe_name in recipes:
                    recipe_info = recipes[recipe_name]
                    
                    # Estimate calories
                    cal_success, cal_result = estimate_calories(
                        recipe_name,
                        recipe_info['ingredients'],
                        recipe_info['recipe']
                    )
                    
                    if cal_success:
                        # Save calorie data
                        save_calorie_data(
                            recipe_name,
                            cal_result['total_calories'],
                            cal_result['ingredient_calories']
                        )
                        print(f"✓ Estimated {cal_result['total_calories']} kcal for {recipe_name}")
                    else:
                        print(f"⚠️  Could not estimate calories for {recipe_name}: {cal_result}")
            
            if imported_count == 1:
                return True, f"Successfully imported recipe: {imported_names[0]}\nFrom: {video_title}"
            else:
                return True, f"Successfully imported {imported_count} recipes: {', '.join(imported_names)}\nFrom: {video_title}"
        else:
            error_message = "Error saving recipe(s) to database"
            save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
            return False, error_message
            
    except Exception as e:
        error_message = f"Unexpected error: {str(e)}"
        save_youtube_extraction_data(url, captions, llm_response, recipe_data, status, error_message)
        return False, error_message


# Terminal Mode Functions
def manage_recipes_menu():
    """Submenu for managing recipes"""
    while True:
        print("\n" + "="*50)
        print("📋 MANAGE RECIPES")
        print("="*50)
        print("\n1. ➕ Add new recipe")
        print("2. 📋 View all recipes")
        print("3. ⬅️  Back to main menu")
        print("X. ❌ Exit app")

        choice = input("\nSelect an option (1-3, X): ").strip().upper()

        if choice == "1":
            add_recipe_terminal()
        elif choice == "2":
            list_all_recipes()
        elif choice == "3":
            break  # Back to main menu
        elif choice == "X":
            print("\n👋 Goodbye!")
            exit(0)
        else:
            print("\n❌ Invalid option. Please select 1-3 or X.")

def import_export_menu():
    """Submenu for import/export operations"""
    while True:
        print("\n" + "="*50)
        print("🔄 IMPORT/EXPORT")
        print("="*50)
        print("\n1. 📥 Import from JSON file")
        print("2. 📤 Export to JSON file")
        print("3. 📺 Import from YouTube video")
        print("4. ⬅️  Back to main menu")
        print("X. ❌ Exit app")

        choice = input("\nSelect an option (1-4, X): ").strip().upper()

        if choice == "1":
            import_recipes_terminal()
        elif choice == "2":
            export_recipes_terminal()
        elif choice == "3":
            result = import_youtube_recipe_terminal()
            if result == 'main_menu':
                break  # Go back to main menu
        elif choice == "4":
            break  # Back to main menu
        elif choice == "X":
            print("\n👋 Goodbye!")
            exit(0)
        else:
            print("\n❌ Invalid option. Please select 1-4 or X.")

def terminal_mode():
    """Run the app in terminal/CLI mode"""
    init_db()

    while True:
        print("\n" + "="*50)
        print("🍳 RECIPE MANAGER")
        print("="*50)
        print("\n1. 🎲 Random Recipe (What shall we cook?)")
        print("2. 🔍 Search Recipes")
        print("3. 📋 List & Manage Recipes")
        print("4. 🔄 Import/Export")
        print("X. ❌ Exit app")

        choice = input("\nSelect an option (1-4, X): ").strip().upper()

        if choice == "1":
            show_random_recipe()
        elif choice == "2":
            search_recipes_terminal()
        elif choice == "3":
            manage_recipes_menu()
        elif choice == "4":
            import_export_menu()
        elif choice == "X":
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid option. Please select 1-4 or X.")

def show_random_recipe():
    """Display a random recipe in terminal"""
    recipes = load_recipes()

    if not recipes:
        print("\n❌ No recipes in database yet!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    dish_name = random.choice(list(recipes.keys()))
    recipe_data = recipes[dish_name]

    print("\n" + "="*50)
    print(f"🍽️  {dish_name}")
    print("="*50)
    print(f"\n📂 Category: {recipe_data['category']}")
    
    # Display YouTube info if available
    if recipe_data.get('youtube_url'):
        print(f"\n📺 From YouTube: {recipe_data.get('youtube_title', 'Unknown')}")
        if recipe_data.get('youtube_channel'):
            print(f"   Channel: {recipe_data['youtube_channel']}")
        print(f"   URL: {recipe_data['youtube_url']}")
    
    print(f"\n🛒 Ingredients:\n{recipe_data['ingredients']}")
    print(f"\n👨‍🍳 Recipe Steps:\n{recipe_data['recipe']}")
    
    # Display calorie info or fetch if not available
    if recipe_data.get('total_calories'):
        print(f"\n🔥 Calories: {recipe_data['total_calories']} kcal (total)")
        if recipe_data.get('ingredient_calories'):
            print(f"\n📊 Calorie Breakdown:\n{recipe_data['ingredient_calories']}")
    else:
        # Calories not available - fetch them
        print("\n⏳ Fetching calorie estimates...")
        cal_success, cal_result = estimate_calories(
            dish_name,
            recipe_data['ingredients'],
            recipe_data['recipe']
        )
        
        if cal_success:
            save_calorie_data(
                dish_name,
                cal_result['total_calories'],
                cal_result['ingredient_calories']
            )
            print(f"\n🔥 Calories: {cal_result['total_calories']} kcal (total)")
            print(f"\n📊 Calorie Breakdown:\n{cal_result['ingredient_calories']}")
        else:
            print(f"\n⚠️  Could not estimate calories: {cal_result}")
    
    print("="*50)

    input("\nPress Enter to continue (or X to exit app)...")

def add_recipe_terminal():
    """Add a new recipe via terminal"""
    print("\n" + "="*50)
    print("➕ ADD NEW RECIPE")
    print("="*50)

    dish_name = input("\nDish Name (or X to exit app): ").strip()
    if not dish_name:
        print("❌ Dish name is required!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    category = input("Category (optional): ").strip()

    print("\nIngredients (enter each ingredient, press Enter twice when done):")
    ingredients_list = []
    while True:
        ingredient = input("  - ").strip()
        if not ingredient:
            break
        ingredients_list.append(ingredient)

    if not ingredients_list:
        print("❌ At least one ingredient is required!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    ingredients = "\n".join(ingredients_list)

    print("\nRecipe Steps (enter each step, press Enter twice when done):")
    steps_list = []
    step_num = 1
    while True:
        step = input(f"  {step_num}. ").strip()
        if not step:
            break
        steps_list.append(f"{step_num}. {step}")
        step_num += 1

    if not steps_list:
        print("❌ At least one recipe step is required!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    recipe_steps = "\n".join(steps_list)

    success = save_recipe(
        dish_name,
        category or "Uncategorized",
        ingredients,
        recipe_steps
    )

    if success:
        print(f"\n✅ Recipe '{dish_name}' added successfully!")
    else:
        print("\n❌ Error saving recipe to database!")

    input("\nPress Enter to continue (or X to exit app)...")

def list_all_recipes():
    """List all recipes in the database"""
    recipes = load_recipes()

    if not recipes:
        print("\n❌ No recipes in database yet!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    # Convert to list for indexing
    recipes_list = list(recipes.items())

    while True:
        print("\n" + "="*50)
        print(f"📋 ALL RECIPES ({len(recipes)} total)")
        print("="*50)

        for i, (dish_name, data) in enumerate(recipes_list, 1):
            print(f"\n{i}. {dish_name}")
            print(f"   Category: {data['category']}")

        print("\n" + "="*50)
        print("\nEnter recipe number to view details")
        print("Or press Enter to go back to main menu")
        print("Enter X to exit app")

        choice = input("\nYour choice: ").strip()

        if not choice:
            break
        
        if choice.upper() == 'X':
            print("\n👋 Goodbye!")
            exit(0)

        try:
            recipe_num = int(choice)
            if 1 <= recipe_num <= len(recipes_list):
                result = view_recipe_details(recipes_list[recipe_num - 1])
                if result == 'main_menu':
                    break  # Exit to main menu
                elif result == 'deleted':
                    # Reload recipes after deletion
                    recipes = load_recipes()
                    if not recipes:
                        print("\n❌ No more recipes in database!")
                        input("\nPress Enter to continue...")
                        break
                    recipes_list = list(recipes.items())
            else:
                print(f"\n❌ Please enter a number between 1 and {len(recipes_list)}")
                input("\nPress Enter to continue (or X to exit app)...")
        except ValueError:
            print("\n❌ Please enter a valid number")
            input("\nPress Enter to continue (or X to exit app)...")

def view_recipe_details(recipe_tuple):
    """View detailed information for a single recipe"""
    dish_name, data = recipe_tuple

    while True:
        print("\n" + "="*50)
        print(f"🍽️  {dish_name}")
        print("="*50)
        print(f"\n📂 Category: {data['category']}")

        # Show YouTube info if available
        if data.get('youtube_title'):
            print(f"\n📺 From YouTube: {data['youtube_title']}")
            if data.get('youtube_channel'):
                print(f"   Channel: {data['youtube_channel']}")
        if data.get('youtube_url'):
            print(f"   URL: {data['youtube_url']}")
        
        print(f"\n🛒 Ingredients:")
        print("-" * 50)
        print(data['ingredients'])
        print("\n👨‍🍳 Recipe Steps:")
        print("-" * 50)
        print(data['recipe'])
        
        # Display or fetch calorie info
        if data.get('total_calories'):
            print(f"\n🔥 Calories: {data['total_calories']} kcal (total)")
            if data.get('ingredient_calories'):
                print(f"\n📊 Calorie Breakdown:")
                print("-" * 50)
                print(data['ingredient_calories'])
        else:
            # Calories not available - fetch them
            print("\n⏳ Fetching calorie estimates...")
            cal_success, cal_result = estimate_calories(
                dish_name,
                data['ingredients'],
                data['recipe']
            )
            
            if cal_success:
                save_calorie_data(
                    dish_name,
                    cal_result['total_calories'],
                    cal_result['ingredient_calories']
                )
                data['total_calories'] = cal_result['total_calories']
                data['ingredient_calories'] = cal_result['ingredient_calories']
                print(f"\n🔥 Calories: {cal_result['total_calories']} kcal (total)")
                print(f"\n📊 Calorie Breakdown:")
                print("-" * 50)
                print(cal_result['ingredient_calories'])
            else:
                print(f"\n⚠️  Could not estimate calories: {cal_result}")
        
        print("="*50)

        print("\nOptions:")
        print("  [Enter] - Back to recipe list")
        print("  [d] - Delete this recipe")
        print("  [m] - Main menu")
        print("  [X] - Exit app")

        choice = input("\nYour choice: ").strip().lower()

        if choice == 'x':
            print("\n👋 Goodbye!")
            exit(0)
        elif choice == 'm':
            return 'main_menu'
        elif choice == 'd':
            # Confirm deletion
            print("\n⚠️  WARNING: You are about to delete this recipe!")
            if data.get('youtube_url'):
                print("Note: This recipe was imported from YouTube. The download folder will be kept.")
            
            confirm = input(f"\nType 'DELETE' to confirm deletion of '{dish_name}': ").strip()
            
            if confirm == 'DELETE':
                if delete_recipe(dish_name):
                    print(f"\n✅ Recipe '{dish_name}' has been deleted successfully!")
                    if data.get('youtube_url'):
                        print("YouTube download folder has been preserved.")
                    input("\nPress Enter to return to recipe list...")
                    return 'deleted'  # Signal that recipe was deleted
                else:
                    print(f"\n❌ Error deleting recipe '{dish_name}'!")
                    input("\nPress Enter to continue...")
            else:
                print("\n❌ Deletion cancelled.")
                input("\nPress Enter to continue...")
        else:
            return  # Go back to recipe list

def export_recipes_terminal():
    """Export recipes to JSON via terminal"""
    print("\n" + "="*50)
    print("📤 EXPORT RECIPES TO JSON")
    print("="*50)

    filename = input("\nEnter filename (press Enter for 'recipes_export.json', or X to exit app): ").strip()
    if not filename:
        filename = "recipes_export.json"

    if not filename.endswith('.json'):
        filename += '.json'

    success, message = export_recipes_to_json(filename)

    if success:
        print(f"\n✅ {message}")
    else:
        print(f"\n❌ {message}")

    input("\nPress Enter to continue (or X to exit app)...")

def import_recipes_terminal():
    """Import recipes from JSON via terminal"""
    print("\n" + "="*50)
    print("📥 IMPORT RECIPES FROM JSON")
    print("="*50)

    filename = input("\nEnter filename to import (or X to exit app): ").strip()

    if not filename:
        print("\n❌ Filename is required!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    success, message = import_recipes_from_json(filename)

    if success:
        print(f"\n✅ {message}")
    else:
        print(f"\n❌ {message}")

    input("\nPress Enter to continue (or X to exit app)...")

def search_recipes_terminal():
    """Search recipes by name, ingredients, or recipe steps"""
    print("\n" + "="*50)
    print("🔍 SEARCH RECIPES")
    print("="*50)
    print("\nYou can search by name, ingredients, recipe steps, or calories.")
    print("\nExamples:")
    print("  • 'pasta' - search for pasta recipes")
    print("  • 'saute' - recipes with sauteing")
    print("  • 'no deep fry' - exclude deep fried recipes")
    print("  • 'garlic no cabbage' - has garlic, no cabbage")
    print("  • 'pasta less than 2000 calories' - pasta under 2000 cal")
    print("  • 'no mushrooms under 1500' - no mushrooms, under 1500 cal")
    print("  • 'between 1000 and 2000 calories' - calorie range")
    print("\nCalorie filters: 'less than X', 'under X', 'more than X', 'between X and Y'")

    search_term = input("\nEnter search term (or X to exit app): ").strip()
    
    if not search_term:
        print("\n❌ Search term is required!")
        input("\nPress Enter to continue...")
        return
    
    if search_term.upper() == 'X':
        print("\n👋 Goodbye!")
        exit(0)
    
    recipes = search_recipes(search_term)
    
    if not recipes:
        print(f"\n❌ No recipes found matching '{search_term}'")
        input("\nPress Enter to continue...")
        return
    
    # Convert to list for indexing
    recipes_list = list(recipes.items())
    
    while True:
        print("\n" + "="*50)
        print(f"🔍 SEARCH RESULTS for '{search_term}' ({len(recipes)} found)")
        print("="*50)
        
        for i, (dish_name, data) in enumerate(recipes_list, 1):
            print(f"\n{i}. {dish_name}")
            print(f"   Category: {data['category']}")
        
        print("\n" + "="*50)
        print("\nEnter recipe number to view details")
        print("Or press Enter to go back")
        print("Enter X to exit app")
        
        choice = input("\nYour choice: ").strip()
        
        if not choice:
            break
        
        if choice.upper() == 'X':
            print("\n👋 Goodbye!")
            exit(0)
        
        try:
            recipe_num = int(choice)
            if 1 <= recipe_num <= len(recipes_list):
                result = view_recipe_details(recipes_list[recipe_num - 1])
                if result == 'main_menu':
                    return  # Exit to main menu
                elif result == 'deleted':
                    # Reload search results after deletion
                    recipes = search_recipes(search_term)
                    if not recipes:
                        print(f"\n❌ No more recipes matching '{search_term}'!")
                        input("\nPress Enter to continue...")
                        break
                    recipes_list = list(recipes.items())
            else:
                print(f"\n❌ Please enter a number between 1 and {len(recipes_list)}")
                input("\nPress Enter to continue...")
        except ValueError:
            print("\n❌ Please enter a valid number")
            input("\nPress Enter to continue...")

def import_youtube_recipe_terminal():
    """Import recipe from YouTube URL via terminal"""
    print("\n" + "="*50)
    print("📺 IMPORT RECIPE FROM YOUTUBE")
    print("="*50)

    url = input("\nEnter YouTube video URL (or X to exit app): ").strip()

    if not url:
        print("\n❌ URL is required!")
        input("\nPress Enter to continue (or X to exit app)...")
        return

    print("\n⏳ Fetching captions and extracting recipe...")
    print("This may take a moment...")

    # Define confirmation callback for terminal mode
    def confirm_recipes(recipes_list):
        """Let user select which recipes to import"""
        print("\n" + "="*60)
        print(f"📋 FOUND {len(recipes_list)} RECIPE(S)")
        print("="*60)
        
        # Display all found recipes
        for i, recipe in enumerate(recipes_list, 1):
            print(f"\n{i}. {recipe['dish_name']}")
            print(f"   Category: {recipe.get('category', 'N/A')}")
            
            # Show preview of ingredients
            ingredients_preview = recipe['ingredients'][:150]
            if len(recipe['ingredients']) > 150:
                ingredients_preview += "..."
            print(f"   Ingredients: {ingredients_preview}")
        
        print("\n" + "="*60)
        
        # Special handling for single recipe
        if len(recipes_list) == 1:
            print("\nPress Enter to add recipe")
            print("Enter M to go back to main menu")
            print("Enter B to go back to previous menu")
            print("Enter X to exit app")
            
            choice = input("\nYour choice: ").strip().upper()
            
            if choice == '':
                return recipes_list  # Add the recipe
            elif choice == 'M':
                return 'main_menu'  # Signal to go to main menu
            elif choice == 'B':
                return 'back'  # Signal to go to previous menu
            elif choice == 'X':
                print("\n👋 Goodbye!")
                exit(0)
            else:
                return []  # Cancel
        
        # Multiple recipes - show selection options
        print("\nWhich recipes would you like to import?")
        print("  - Enter recipe numbers separated by commas (e.g., 1,3,4)")
        print("  - Enter 'all' to import all recipes")
        print("  - Press Enter to cancel")
        print("  - Enter X to exit app")
        
        choice = input("\nYour choice: ").strip().lower()
        
        if not choice:
            return []  # Cancel
        
        if choice == 'x':
            print("\n👋 Goodbye!")
            exit(0)
        
        if choice == 'all':
            return recipes_list  # Import all
        
        # Parse selection
        try:
            selected_indices = [int(x.strip()) for x in choice.split(',')]
            selected_recipes = []
            
            for idx in selected_indices:
                if 1 <= idx <= len(recipes_list):
                    selected_recipes.append(recipes_list[idx - 1])
                else:
                    print(f"\n⚠️  Warning: Recipe number {idx} is out of range, skipping...")
            
            if not selected_recipes:
                print("\n❌ No valid recipes selected!")
                return []
            
            # Confirm selection
            print(f"\n✓ Selected {len(selected_recipes)} recipe(s):")
            for recipe in selected_recipes:
                print(f"  - {recipe['dish_name']}")
            
            confirm = input("\nProceed with import? (y/n, or X to exit app): ").strip().lower()
            if confirm == 'x':
                print("\n👋 Goodbye!")
                exit(0)
            if confirm == 'y':
                return selected_recipes
            else:
                return []
        
        except ValueError:
            print("\n❌ Invalid input! Please enter numbers separated by commas.")
            return []
    
    success, message = import_recipe_from_youtube(url, confirm_callback=confirm_recipes)

    # Check for navigation signals
    if message == 'main_menu':
        return 'main_menu'
    elif message == 'back':
        return
    
    if success:
        print(f"\n✅ {message}")
    else:
        print(f"\n❌ {message}")

    input("\nPress Enter to continue (or X to exit app)...")


# GUI Mode (PyForms)
try:
    import pyforms
    from pyforms.basewidget import BaseWidget
    from pyforms.controls import ControlText, ControlTextArea, ControlButton, ControlList, ControlFile
    PYFORMS_AVAILABLE = True
except ImportError:
    PYFORMS_AVAILABLE = False

if PYFORMS_AVAILABLE:
    class AddRecipeForm(BaseWidget):
        """Separate form for adding recipes"""

        def __init__(self, parent_app):
            super(AddRecipeForm, self).__init__('Add New Recipe')

            self.parent_app = parent_app

            # Set modern Material Design colors
            self.setStyleSheet("""
                QWidget {
                    background-color: #FAFAFA;
                    color: #212121;
                    font-family: 'Roboto', 'Segoe UI', sans-serif;
                }
                QLineEdit, QTextEdit, QPlainTextEdit {
                    background-color: #FFFFFF;
                    border: 1px solid #E0E0E0;
                    border-radius: 4px;
                    padding: 8px;
                    color: #212121;
                }
                QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
                    border: 2px solid #6200EE;
                }
                QPushButton {
                    background-color: #6200EE;
                    color: #FFFFFF;
                    border: none;
                    border-radius: 4px;
                    padding: 10px 20px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #7C4DFF;
                }
                QPushButton:pressed {
                    background-color: #4A00C6;
                }
                QLabel {
                    color: #424242;
                    font-size: 12px;
                    font-weight: 500;
                }
            """)

            # Input fields for adding new recipe
            self._dish_name = ControlText('Dish Name')
            self._category = ControlText('Category')
            self._ingredients = ControlTextArea('Ingredients (one per line)')
            self._recipe_steps = ControlTextArea('Recipe Steps')
            self._add_btn = ControlButton('Add Recipe')
            self._status = ControlText('Status')
            self._status.readonly = True

            # Button action
            self._add_btn.value = self._add_recipe_action

            # Layout
            self.formset = [
                ('_dish_name', '_category'),
                '_ingredients',
                '_recipe_steps',
                '_add_btn',
                '_status'
            ]

        def _add_recipe_action(self):
            """Add a new recipe to the database"""
            dish_name = self._dish_name.value
            category = self._category.value
            ingredients = self._ingredients.value
            recipe_steps = self._recipe_steps.value

            if not dish_name or not ingredients or not recipe_steps:
                self._status.value = "❌ Please fill in all required fields!"
                return

            success = save_recipe(
                dish_name,
                category or "Uncategorized",
                ingredients,
                recipe_steps
            )

            if success:
                self._status.value = f"✅ Recipe '{dish_name}' added successfully!"
                # Clear input fields
                self._dish_name.value = ""
                self._category.value = ""
                self._ingredients.value = ""
                self._recipe_steps.value = ""

                # Reload recipe list in parent
                if self.parent_app:
                    self.parent_app._load_recipe_list()
            else:
                self._status.value = "❌ Error saving recipe to database!"

    class RecipeApp(BaseWidget):

        def __init__(self, *args, **kwargs):
            super(RecipeApp, self).__init__('Recipe Manager')

            # Set fixed window size
            self.setMinimumWidth(1200)
            self.setMinimumHeight(700)
            self.setMaximumWidth(1200)
            self.setMaximumHeight(700)

            # Set modern Material Design theme
            self.setStyleSheet("""
                QWidget {
                    background-color: #FAFAFA;
                    color: #212121;
                    font-family: 'Roboto', 'Segoe UI', sans-serif;
                }
                QLineEdit, QTextEdit, QPlainTextEdit {
                    background-color: #FFFFFF;
                    border: 1px solid #E0E0E0;
                    border-radius: 4px;
                    padding: 8px;
                    color: #212121;
                }
                QTableWidget {
                    background-color: #FFFFFF;
                    alternate-background-color: #F5F5F5;
                    gridline-color: #E0E0E0;
                    border: 1px solid #E0E0E0;
                    border-radius: 4px;
                }
                QTableWidget::item {
                    padding: 8px;
                    color: #212121;
                }
                QTableWidget::item:selected {
                    background-color: #E8DEF8;
                    color: #1D1B20;
                }
                QHeaderView::section {
                    background-color: #6200EE;
                    color: #FFFFFF;
                    padding: 10px;
                    border: none;
                    font-weight: bold;
                }
                QPushButton {
                    background-color: #6200EE;
                    color: #FFFFFF;
                    border: none;
                    border-radius: 4px;
                    padding: 10px 20px;
                    font-weight: bold;
                    min-height: 36px;
                }
                QPushButton:hover {
                    background-color: #7C4DFF;
                }
                QPushButton:pressed {
                    background-color: #4A00C6;
                }
                QPushButton#secondaryButton {
                    background-color: #03DAC6;
                    color: #000000;
                }
                QPushButton#secondaryButton:hover {
                    background-color: #00C4B4;
                }
                QLabel {
                    color: #424242;
                    font-size: 12px;
                    font-weight: 500;
                }
                QSplitter::handle {
                    background-color: #E0E0E0;
                    width: 2px;
                }
            """)

            # Top row buttons - all in one row
            self._random_btn = ControlButton('🎲 What shall we cook?')
            self._search_btn = ControlButton('🔍 Search Recipes')
            self._add_recipe_btn = ControlButton('➕ Add New Recipe')
            self._import_btn = ControlButton('📥 Import Recipes')
            self._youtube_btn = ControlButton('📺 Import from YouTube')
            self._export_btn = ControlButton('📤 Export Selected')

            # Left pane - Recipe navigator with sortable headers
            self._recipe_list = ControlList('All Recipes')
            self._recipe_list.select_entire_row = True
            self._recipe_list.horizontal_headers = ['Dish Name', 'Category']

            # Right pane - Recipe display
            self._dish_display = ControlTextArea('Recipe Details')
            self._dish_display.readonly = True
            self._dish_display.value = """
╔══════════════════════════════════════════╗
║                                          ║
║        🍳 RECIPE MANAGER                ║
║                                          ║
║   Select a recipe from the list         ║
║   or click "What shall we cook?"        ║
║   to get a random suggestion!           ║
║                                          ║
╚══════════════════════════════════════════╝
"""

            # Button actions
            self._random_btn.value = self._random_recipe_action
            self._search_btn.value = self._search_recipes_action
            self._recipe_list.item_selection_changed_event = self._recipe_selected
            self._add_recipe_btn.value = self._open_add_recipe_form
            self._import_btn.value = self._import_recipes_action
            self._youtube_btn.value = self._import_youtube_action
            self._export_btn.value = self._export_selected_recipe

            # Load recipe list
            self._load_recipe_list()

            # Layout - Fixed proportions with proper formset structure
            # All buttons in one row, then two columns for list and display
            self.formset = [
                ('_random_btn', '_search_btn', '_add_recipe_btn', '_import_btn', '_youtube_btn', '_export_btn'),
                ('_recipe_list', '_dish_display'),
                ('_recipe_list', '_dish_display'),
                ('_recipe_list', '_dish_display'),
                ('_recipe_list', '_dish_display'),
                ('_recipe_list', '_dish_display'),
            ]

        def _import_youtube_action(self):
            """Import recipe from YouTube URL"""
            try:
                from PyQt5.QtWidgets import QInputDialog, QMessageBox

                url, ok = QInputDialog.getText(
                    None,
                    "Import from YouTube",
                    "Enter YouTube video URL:"
                )

                if ok and url:
                    # Define reimport callback for GUI
                    def gui_reimport_callback(url, existing_recipes):
                        """Ask user if they want to re-import"""
                        recipe_names = "\n".join([f"  • {r['dish_name']}" for r in existing_recipes])
                        msg = QMessageBox()
                        msg.setIcon(QMessageBox.Warning)
                        msg.setWindowTitle("URL Already Imported")
                        msg.setText(f"This YouTube URL has already been imported!\n\n"
                                  f"Found {len(existing_recipes)} existing recipe(s):\n{recipe_names}\n\n"
                                  f"Do you want to re-import this video?")
                        msg.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
                        msg.setDefaultButton(QMessageBox.No)
                        
                        result = msg.exec_()
                        return result == QMessageBox.Yes
                    
                    self._dish_display.value = """
╔══════════════════════════════════════════╗
║                                          ║
║      ⏳ IMPORTING FROM YOUTUBE...       ║
║                                          ║
║   Fetching captions and extracting      ║
║   recipe using AI...                     ║
║   This may take a moment...              ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                    # Force UI update
                    from PyQt5.QtWidgets import QApplication
                    QApplication.processEvents()

                    success, message = import_recipe_from_youtube(url, reimport_callback=gui_reimport_callback)

                    if success:
                        self._load_recipe_list()
                        self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║         ✅ IMPORT SUCCESSFUL            ║
║                                          ║
║   {message}
║                                          ║
║   Check the recipe list!                 ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                    else:
                        self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║           ❌ IMPORT FAILED              ║
║                                          ║
║   {message}
║                                          ║
╚══════════════════════════════════════════╝
"""
            except Exception as e:
                self._dish_display.value = f"Error: {str(e)}"

        def _import_recipes_action(self):
            """Import recipes from JSON file"""
            try:
                from PyQt5.QtWidgets import QFileDialog
                filename, _ = QFileDialog.getOpenFileName(
                    None,
                    "Select JSON file to import",
                    "",
                    "JSON Files (*.json)"
                )

                if filename:
                    success, message = import_recipes_from_json(filename)
                    if success:
                        self._load_recipe_list()
                        self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║           ✅ IMPORT SUCCESSFUL          ║
║                                          ║
║   {message}
║                                          ║
╚══════════════════════════════════════════╝
"""
                    else:
                        self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║           ❌ IMPORT FAILED              ║
║                                          ║
║   {message}
║                                          ║
╚══════════════════════════════════════════╝
"""
            except Exception as e:
                self._dish_display.value = f"Error: {str(e)}"

        def _export_selected_recipe(self):
            """Export the currently selected recipe to JSON"""
            selected_index = self._recipe_list.selected_row_index

            if selected_index is None or selected_index < 0:
                self._dish_display.value = """
╔══════════════════════════════════════════╗
║                                          ║
║   ⚠️  Please select a recipe to export  ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                return

            if selected_index >= len(self._recipe_list.value):
                return

            dish_name = self._recipe_list.value[selected_index][0]
            recipes = load_recipes()

            if dish_name not in recipes:
                return

            try:
                from PyQt5.QtWidgets import QFileDialog
                filename, _ = QFileDialog.getSaveFileName(
                    None,
                    "Save recipe as JSON",
                    f"{dish_name}.json",
                    "JSON Files (*.json)"
                )

                if filename:
                    # Export single recipe
                    recipe_data = recipes[dish_name]
                    export_data = [{
                        "dish_name": dish_name,
                        "category": recipe_data["category"],
                        "ingredients": recipe_data["ingredients"],
                        "recipe": recipe_data["recipe"]
                    }]

                    import json
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(export_data, f, indent=2, ensure_ascii=False)

                    self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║         ✅ EXPORT SUCCESSFUL            ║
║                                          ║
║   Recipe exported to:                    ║
║   {filename}
║                                          ║
╚══════════════════════════════════════════╝
"""
            except Exception as e:
                self._dish_display.value = f"Error exporting: {str(e)}"

        def _open_add_recipe_form(self):
            """Open the add recipe form in a separate window"""
            add_form = AddRecipeForm(self)
            add_form.parent = self
            add_form.show()

        def _load_recipe_list(self):
            """Load all recipes into the list control"""
            recipes = load_recipes()
            self._recipe_list.clear()

            for dish_name, data in recipes.items():
                self._recipe_list += [dish_name, data['category']]

        def _recipe_selected(self):
            """Handle recipe selection from list"""
            selected_index = self._recipe_list.selected_row_index

            if selected_index is None or selected_index < 0:
                return

            if selected_index >= len(self._recipe_list.value):
                return

            dish_name = self._recipe_list.value[selected_index][0]
            recipes = load_recipes()

            if dish_name in recipes:
                self._display_recipe(dish_name, recipes[dish_name])

        def _display_recipe(self, dish_name, data):
            """Display recipe details in the right pane"""
            youtube_info = ""
            if data.get('youtube_title'):
                youtube_info = f"\n📺 From YouTube: {data['youtube_title']}"
                if data.get('youtube_channel'):
                    youtube_info += f"\n   Channel: {data['youtube_channel']}"
            if data.get('youtube_url'):
                youtube_info += f"\n   URL: {data['youtube_url']}\n"
            
            # Check if calories are available, if not fetch them
            calorie_info = ""
            if data.get('total_calories'):
                calorie_info = f"\n─────────────────────────────────────────────\n🔥 CALORIES\n─────────────────────────────────────────────\n\nTotal: {data['total_calories']} kcal\n"
                if data.get('ingredient_calories'):
                    calorie_info += f"\n📊 Breakdown:\n{data['ingredient_calories']}\n"
            else:
                # Fetch calories in background
                calorie_info = "\n─────────────────────────────────────────────\n🔥 CALORIES\n─────────────────────────────────────────────\n\n⏳ Calculating calorie estimates...\n"
                
                # Fetch and update
                cal_success, cal_result = estimate_calories(
                    dish_name,
                    data['ingredients'],
                    data['recipe']
                )
                
                if cal_success:
                    save_calorie_data(
                        dish_name,
                        cal_result['total_calories'],
                        cal_result['ingredient_calories']
                    )
                    calorie_info = f"\n─────────────────────────────────────────────\n🔥 CALORIES\n─────────────────────────────────────────────\n\nTotal: {cal_result['total_calories']} kcal\n"
                    if cal_result.get('ingredient_calories'):
                        calorie_info += f"\n📊 Breakdown:\n{cal_result['ingredient_calories']}\n"
                else:
                    calorie_info = f"\n─────────────────────────────────────────────\n🔥 CALORIES\n─────────────────────────────────────────────\n\n⚠️  Could not estimate calories\n"
            
            display_text = f"""
╔══════════════════════════════════════════╗
  🍽️  {dish_name}
╚══════════════════════════════════════════╝

📂 Category: {data['category']}{youtube_info}

─────────────────────────────────────────────
🛒 INGREDIENTS
─────────────────────────────────────────────

{data['ingredients']}

─────────────────────────────────────────────
👨‍🍳 RECIPE STEPS
─────────────────────────────────────────────

{data['recipe']}{calorie_info}

═════════════════════════════════════════════
"""
            self._dish_display.value = display_text

        def _random_recipe_action(self):
            """Pick a random recipe from the database"""
            recipes = load_recipes()

            if not recipes:
                self._dish_display.value = """
╔══════════════════════════════════════════╗
║                                          ║
║     ❌ No recipes in database yet!      ║
║                                          ║
║   Add some recipes to get started       ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                return

            dish_name = random.choice(list(recipes.keys()))
            recipe_data = recipes[dish_name]

            self._display_recipe(dish_name, recipe_data)

            # Select the recipe in the list
            for i, row in enumerate(self._recipe_list.value):
                if row[0] == dish_name:
                    self._recipe_list.selected_row_index = i
                    break

        def _search_recipes_action(self):
            """Search recipes by name or ingredients"""
            try:
                from PyQt5.QtWidgets import QInputDialog

                search_term, ok = QInputDialog.getText(
                    None,
                    "Search Recipes",
                    "Enter search term (recipe name, ingredient, or calorie filter):\n"
                    "Examples: 'pasta', 'no mushrooms', 'less than 2000 calories'\n"
                    "(Leave empty to show all recipes)"
                )

                if ok:
                    if not search_term or not search_term.strip():
                        # Empty search - show all recipes
                        self._load_recipe_list()
                        self._dish_display.value = """
╔══════════════════════════════════════════╗
║                                          ║
║     📋 SHOWING ALL RECIPES              ║
║                                          ║
║   Select a recipe from the list         ║
║   to view details                       ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                        return

                    search_term = search_term.strip()

                    # Search in database
                    results = search_recipes(search_term)

                    if not results:
                        self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║         🔍 NO RESULTS FOUND             ║
║                                          ║
║   No recipes matching "{search_term}"
║   were found in the database.           ║
║                                          ║
║   Try a different search term!          ║
║                                          ║
╚══════════════════════════════════════════╝
"""
                        return

                    # Update the recipe list with search results
                    self._recipe_list.clear()
                    for dish_name, data in results.items():
                        self._recipe_list += [dish_name, data['category']]

                    # Show search results message
                    self._dish_display.value = f"""
╔══════════════════════════════════════════╗
║                                          ║
║       🔍 SEARCH RESULTS                 ║
║                                          ║
║   Found {len(results)} recipe(s) matching:
║   "{search_term}"
║                                          ║
║   Select a recipe from the list         ║
║   to view details                       ║
║                                          ║
╚══════════════════════════════════════════╝
"""
            except Exception as e:
                self._dish_display.value = f"Error during search: {str(e)}"


if __name__ == "__main__":
    # Initialize database
    init_db()

    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Recipe Manager - Organize your recipes')
    parser.add_argument('-t', '--terminal', action='store_true', help='Run in terminal mode')
    parser.add_argument('-y', '--youtube', type=str, metavar='URL', help='Import recipe from YouTube URL (CLI only)')
    parser.add_argument('--no-confirm', action='store_true', help='Skip confirmation prompt when importing from YouTube (imports all recipes)')
    
    args = parser.parse_args()
    
    # Handle YouTube import directly from command line
    if args.youtube:
        print("\n" + "="*60)
        print("📺 IMPORTING RECIPE FROM YOUTUBE")
        print("="*60)
        print(f"\nURL: {args.youtube}")
        print("\nProcessing... This may take a moment...")
        
        # Define CLI confirmation callback
        def cli_confirm_recipes(recipes_list):
            """CLI confirmation for recipe import"""
            if args.no_confirm:
                # Skip confirmation, import all
                return recipes_list
            
            print("\n" + "="*60)
            print(f"📋 FOUND {len(recipes_list)} RECIPE(S)")
            print("="*60)
            
            # Display all found recipes
            for i, recipe in enumerate(recipes_list, 1):
                print(f"\n{i}. {recipe['dish_name']}")
                print(f"   Category: {recipe.get('category', 'N/A')}")
                
                # Show preview of ingredients
                ingredients_preview = recipe['ingredients'][:100]
                if len(recipe['ingredients']) > 100:
                    ingredients_preview += "..."
                print(f"   Preview: {ingredients_preview}")
            
            print("\n" + "="*60)
            print("\nImport options:")
            print("  - Enter recipe numbers separated by commas (e.g., 1,2)")
            print("  - Enter 'all' to import all recipes")
            print("  - Press Enter to cancel")
            
            choice = input("\nYour choice: ").strip().lower()
            
            if not choice:
                return []  # Cancel
            
            if choice == 'all':
                return recipes_list  # Import all
            
            # Parse selection
            try:
                selected_indices = [int(x.strip()) for x in choice.split(',')]
                selected_recipes = []
                
                for idx in selected_indices:
                    if 1 <= idx <= len(recipes_list):
                        selected_recipes.append(recipes_list[idx - 1])
                    else:
                        print(f"  ⚠️  Recipe number {idx} is out of range, skipping...")
                
                if selected_recipes:
                    print(f"\n✓ Will import {len(selected_recipes)} recipe(s)")
                    return selected_recipes
                else:
                    print("\n❌ No valid recipes selected!")
                    return []
            
            except ValueError:
                print("\n❌ Invalid input!")
                return []
        
        success, message = import_recipe_from_youtube(args.youtube, confirm_callback=cli_confirm_recipes)
        
        print("\n" + "="*60)
        if success:
            print(f"✅ {message}")
        else:
            print(f"❌ {message}")
        print("="*60 + "\n")
        
        sys.exit(0 if success else 1)
    
    # Check for terminal mode argument
    if args.terminal:
        terminal_mode()
    else:
        if PYFORMS_AVAILABLE:
            from pyforms import start_app
            start_app(RecipeApp)
        else:
            print("PyForms not installed. Running in terminal mode...")
            print("To use GUI mode, install: pip install pyforms-gui")
            terminal_mode()

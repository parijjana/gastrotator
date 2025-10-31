#!/usr/bin/env python3
"""
Update existing YouTube recipes with channel information
"""

import sqlite3
from recipe_app import fetch_youtube_metadata, extract_video_id, DB_FILE

def update_youtube_recipes_metadata():
    """Fetch and update channel info for existing YouTube recipes"""
    
    print("="*60)
    print("Update YouTube Recipes with Channel Information")
    print("="*60)
    
    # Get all recipes with YouTube URLs but missing channel info
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT dish_name, youtube_url, youtube_title 
        FROM recipes 
        WHERE youtube_url IS NOT NULL
    ''')
    rows = cursor.fetchall()
    
    if not rows:
        print("\nNo YouTube recipes found in database.")
        conn.close()
        return
    
    print(f"\nFound {len(rows)} YouTube recipe(s)")
    print("\nFetching channel information...\n")
    
    updated_count = 0
    failed_count = 0
    
    for dish_name, youtube_url, current_title in rows:
        print(f"Processing: {dish_name}")
        print(f"  URL: {youtube_url}")
        
        # Extract video ID
        video_id = extract_video_id(youtube_url)
        if not video_id:
            print(f"  ❌ Could not extract video ID")
            failed_count += 1
            continue
        
        # Fetch metadata
        success, result = fetch_youtube_metadata(video_id)
        
        if success and isinstance(result, dict):
            new_title = result.get('title', current_title)
            channel = result.get('channel', 'Unknown Channel')
            
            print(f"  ✅ Title: {new_title}")
            print(f"  ✅ Channel: {channel}")
            
            # Update database
            try:
                cursor.execute('''
                    UPDATE recipes 
                    SET youtube_title = ?, youtube_channel = ?
                    WHERE dish_name = ?
                ''', (new_title, channel, dish_name))
                updated_count += 1
            except Exception as e:
                print(f"  ❌ Error updating database: {e}")
                failed_count += 1
        else:
            print(f"  ❌ Failed to fetch metadata")
            failed_count += 1
        
        print()
    
    # Commit changes
    conn.commit()
    conn.close()
    
    print("="*60)
    print(f"Update complete!")
    print(f"  Updated: {updated_count}")
    print(f"  Failed: {failed_count}")
    print("="*60)

if __name__ == "__main__":
    update_youtube_recipes_metadata()

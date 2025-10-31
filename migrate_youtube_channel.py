#!/usr/bin/env python3
"""
Migration script to add youtube_channel column to existing recipes database
"""

import sqlite3
import sys

DB_FILE = "recipes.db"

def migrate_database():
    """Add youtube_channel column to recipes table if it doesn't exist"""
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Check if column already exists
        cursor.execute("PRAGMA table_info(recipes)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'youtube_channel' not in columns:
            print("Adding youtube_channel column to recipes table...")
            cursor.execute("ALTER TABLE recipes ADD COLUMN youtube_channel TEXT")
            conn.commit()
            print("✅ Migration completed successfully!")
        else:
            print("✅ Column youtube_channel already exists. No migration needed.")
        
        conn.close()
        return True
        
    except sqlite3.Error as e:
        print(f"❌ Error during migration: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    print("="*60)
    print("YouTube Channel Column Migration")
    print("="*60)
    print(f"\nDatabase: {DB_FILE}")
    print("\nThis script will add the 'youtube_channel' column to store")
    print("YouTube channel names for recipes imported from YouTube.\n")
    
    if migrate_database():
        sys.exit(0)
    else:
        sys.exit(1)

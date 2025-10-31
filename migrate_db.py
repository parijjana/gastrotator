import sqlite3

DB_FILE = "recipes.db"

def migrate_database():
    """Add YouTube URL and title columns to existing database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Check if columns exist
    cursor.execute("PRAGMA table_info(recipes)")
    columns = [column[1] for column in cursor.fetchall()]
    
    # Add youtube_url column if it doesn't exist
    if 'youtube_url' not in columns:
        print("Adding youtube_url column...")
        cursor.execute('ALTER TABLE recipes ADD COLUMN youtube_url TEXT')
        print("✓ Added youtube_url column")
    else:
        print("✓ youtube_url column already exists")
    
    # Add youtube_title column if it doesn't exist
    if 'youtube_title' not in columns:
        print("Adding youtube_title column...")
        cursor.execute('ALTER TABLE recipes ADD COLUMN youtube_title TEXT')
        print("✓ Added youtube_title column")
    else:
        print("✓ youtube_title column already exists")
    
    conn.commit()
    conn.close()
    print("\n✅ Database migration complete!")

if __name__ == "__main__":
    migrate_database()

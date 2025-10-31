#!/usr/bin/env python
"""
Test script for YouTube recipe import feature (using Google Gemini)
"""
import os
import sys

def test_youtube_import():
    """Test the YouTube import functionality"""
    print("="*60)
    print("YouTube Recipe Import - Feature Test (Google Gemini)")
    print("="*60)
    
    # Check if packages are installed
    print("\n1. Checking dependencies...")
    try:
        import youtube_transcript_api
        print("   ✅ youtube-transcript-api installed")
    except ImportError:
        print("   ❌ youtube-transcript-api NOT installed")
        print("      Install: pip install youtube-transcript-api")
        return False
    
    try:
        import google.generativeai as genai
        print("   ✅ google-generativeai package installed")
    except ImportError:
        print("   ❌ google-generativeai package NOT installed")
        print("      Install: pip install google-generativeai")
        return False
    
    # Check API key
    print("\n2. Checking Google API key...")
    api_key = os.getenv('GOOGLE_API_KEY')
    if api_key:
        print(f"   ✅ GOOGLE_API_KEY is set ({api_key[:8]}...)")
    else:
        print("   ❌ GOOGLE_API_KEY not set")
        print("      Get a FREE key: https://aistudio.google.com/app/apikey")
        print("      Set it with: $env:GOOGLE_API_KEY = 'your-key-here'")
        return False
    
    print("\n3. Testing URL extraction...")
    from recipe_app import extract_video_id
    
    test_urls = [
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
        "https://youtu.be/dQw4w9WgXcQ",
        "https://www.youtube.com/embed/dQw4w9WgXcQ"
    ]
    
    for url in test_urls:
        video_id = extract_video_id(url)
        if video_id == "dQw4w9WgXcQ":
            print(f"   ✅ Extracted from: {url[:40]}...")
        else:
            print(f"   ❌ Failed to extract from: {url}")
            return False
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60)
    print("\n🎉 Using Google Gemini AI - Completely FREE!")
    print("   - No credit card required")
    print("   - 60 requests per minute")
    print("   - 1,500 requests per day")
    print("\nYou can now use the YouTube import feature:")
    print("\nTerminal Mode:")
    print("  python recipe_app.py -t")
    print("  Select option 6: Import recipe from YouTube")
    print("\nGUI Mode:")
    print("  python recipe_app.py")
    print("  Click '📺 Import from YouTube' button")
    print("\nExample cooking video URLs to try:")
    print("  - Search for 'gordon ramsay scrambled eggs'")
    print("  - Search for 'joshua weissman pasta'")
    print("  - Search for 'babish carbonara'")
    print("\nMake sure the video has captions/subtitles!")
    print("="*60)
    
    return True

if __name__ == "__main__":
    success = test_youtube_import()
    sys.exit(0 if success else 1)

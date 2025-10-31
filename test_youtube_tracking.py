#!/usr/bin/env python
"""
Test script for YouTube URL tracking features
"""

from recipe_app import (
    init_db, save_recipe, load_recipes, 
    check_youtube_url_imported, extract_video_id
)

def test_youtube_tracking():
    print("="*60)
    print("Testing YouTube URL Tracking Features")
    print("="*60)
    
    # Test 1: Save a recipe with YouTube info
    print("\n1. Testing save_recipe with YouTube info...")
    test_url = "https://www.youtube.com/watch?v=test123"
    test_title = "Test Cooking Video"
    
    success = save_recipe(
        "Test YouTube Recipe",
        "Test Category",
        "Ingredient 1\nIngredient 2",
        "Step 1\nStep 2",
        youtube_url=test_url,
        youtube_title=test_title
    )
    
    if success:
        print("   ✓ Recipe saved successfully")
    else:
        print("   ✗ Failed to save recipe")
        return False
    
    # Test 2: Load recipe and verify YouTube fields
    print("\n2. Testing load_recipes with YouTube fields...")
    recipes = load_recipes()
    
    if "Test YouTube Recipe" in recipes:
        recipe = recipes["Test YouTube Recipe"]
        print(f"   ✓ Recipe loaded")
        print(f"   - YouTube URL: {recipe.get('youtube_url')}")
        print(f"   - YouTube Title: {recipe.get('youtube_title')}")
        
        if recipe.get('youtube_url') == test_url:
            print("   ✓ YouTube URL matches")
        else:
            print("   ✗ YouTube URL doesn't match")
            return False
            
        if recipe.get('youtube_title') == test_title:
            print("   ✓ YouTube Title matches")
        else:
            print("   ✗ YouTube Title doesn't match")
            return False
    else:
        print("   ✗ Recipe not found")
        return False
    
    # Test 3: Check duplicate URL detection
    print("\n3. Testing check_youtube_url_imported...")
    found, existing_recipes = check_youtube_url_imported(test_url)
    
    if found:
        print(f"   ✓ URL found in database")
        print(f"   - Found {len(existing_recipes)} recipe(s)")
        
        if len(existing_recipes) > 0:
            print(f"   - Recipe name: {existing_recipes[0]['dish_name']}")
            print("   ✓ Duplicate detection working")
        else:
            print("   ✗ No recipes returned")
            return False
    else:
        print("   ✗ URL not found (should be found)")
        return False
    
    # Test 4: Check non-existent URL
    print("\n4. Testing with non-existent URL...")
    found, existing_recipes = check_youtube_url_imported("https://www.youtube.com/watch?v=nonexistent")
    
    if not found and len(existing_recipes) == 0:
        print("   ✓ Non-existent URL correctly not found")
    else:
        print("   ✗ Non-existent URL incorrectly detected")
        return False
    
    # Test 5: Extract video ID
    print("\n5. Testing video ID extraction...")
    test_urls = [
        ("https://www.youtube.com/watch?v=abc123", "abc123"),
        ("https://youtu.be/xyz789", "xyz789"),
        ("https://www.youtube.com/embed/def456", "def456"),
    ]
    
    all_passed = True
    for url, expected_id in test_urls:
        video_id = extract_video_id(url)
        if video_id == expected_id:
            print(f"   ✓ {url[:40]}... → {video_id}")
        else:
            print(f"   ✗ {url[:40]}... → {video_id} (expected {expected_id})")
            all_passed = False
    
    if not all_passed:
        return False
    
    # Test 6: Recipe without YouTube info (backward compatibility)
    print("\n6. Testing backward compatibility (recipe without YouTube info)...")
    success = save_recipe(
        "Regular Recipe",
        "Regular Category",
        "Regular ingredients",
        "Regular steps"
    )
    
    if success:
        recipes = load_recipes()
        if "Regular Recipe" in recipes:
            recipe = recipes["Regular Recipe"]
            print("   ✓ Regular recipe saved and loaded")
            print(f"   - YouTube URL: {recipe.get('youtube_url')} (should be None)")
            print(f"   - YouTube Title: {recipe.get('youtube_title')} (should be None)")
            
            if recipe.get('youtube_url') is None and recipe.get('youtube_title') is None:
                print("   ✓ Backward compatibility working")
            else:
                print("   ✗ Unexpected YouTube values")
                return False
        else:
            print("   ✗ Regular recipe not found")
            return False
    else:
        print("   ✗ Failed to save regular recipe")
        return False
    
    print("\n" + "="*60)
    print("✅ All tests passed!")
    print("="*60)
    return True

if __name__ == "__main__":
    try:
        init_db()
        success = test_youtube_tracking()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        exit(1)

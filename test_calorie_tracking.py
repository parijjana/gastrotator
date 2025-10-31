"""
Test script for calorie tracking feature
"""
import os
import sqlite3
from recipe_app import (
    init_db, 
    save_recipe, 
    estimate_calories, 
    save_calorie_data, 
    get_calorie_data,
    load_recipes,
    DB_FILE
)

def test_calorie_estimation():
    """Test the calorie estimation feature"""
    print("="*60)
    print("TESTING CALORIE TRACKING FEATURE")
    print("="*60)
    
    # Check if API key is set
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("\n❌ GOOGLE_API_KEY not set. Skipping calorie estimation test.")
        print("   To test calorie estimation, set the environment variable:")
        print("   export GOOGLE_API_KEY='your-key-here'")
        return False
    
    # Initialize database
    print("\n1. Initializing database...")
    init_db()
    
    # Check if calories table exists
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='calories'")
    if cursor.fetchone():
        print("   ✓ Calories table exists")
    else:
        print("   ❌ Calories table not found!")
        conn.close()
        return False
    conn.close()
    
    # Create a test recipe if it doesn't exist
    print("\n2. Creating test recipe...")
    test_recipe_name = "Test Pasta Aglio e Olio"
    test_ingredients = """200g spaghetti
4 cloves garlic, minced
3 tbsp olive oil
1 tsp red pepper flakes
Salt to taste
Fresh parsley for garnish"""
    
    test_steps = """1. Boil pasta in salted water until al dente
2. Heat olive oil in a large pan
3. Add garlic and red pepper flakes, sauté until fragrant
4. Add drained pasta to the pan
5. Toss well to coat with oil
6. Garnish with parsley and serve"""
    
    success = save_recipe(
        test_recipe_name,
        "Italian",
        test_ingredients,
        test_steps
    )
    
    if success:
        print(f"   ✓ Test recipe '{test_recipe_name}' saved")
    else:
        print(f"   ⚠️  Recipe already exists (that's OK)")
    
    # Test calorie estimation
    print("\n3. Testing calorie estimation...")
    print("   ⏳ Calling Gemini AI for calorie estimates...")
    
    cal_success, cal_result = estimate_calories(
        test_recipe_name,
        test_ingredients,
        test_steps
    )
    
    if not cal_success:
        print(f"   ❌ Calorie estimation failed: {cal_result}")
        return False
    
    print(f"   ✓ Calorie estimation successful!")
    print(f"\n   Total Calories: {cal_result['total_calories']} kcal")
    print(f"\n   Ingredient Breakdown:")
    for line in cal_result['ingredient_calories'].split('\n'):
        print(f"     {line}")
    
    # Test saving calorie data
    print("\n4. Testing calorie data storage...")
    save_success = save_calorie_data(
        test_recipe_name,
        cal_result['total_calories'],
        cal_result['ingredient_calories']
    )
    
    if save_success:
        print("   ✓ Calorie data saved to database")
    else:
        print("   ❌ Failed to save calorie data")
        return False
    
    # Test retrieving calorie data
    print("\n5. Testing calorie data retrieval...")
    retrieved_calories = get_calorie_data(test_recipe_name)
    
    if retrieved_calories:
        print("   ✓ Calorie data retrieved successfully")
        print(f"     Total: {retrieved_calories['total_calories']} kcal")
        print(f"     Created: {retrieved_calories['created_at']}")
    else:
        print("   ❌ Failed to retrieve calorie data")
        return False
    
    # Test loading recipes with calorie data
    print("\n6. Testing recipe loading with calories...")
    recipes = load_recipes()
    
    if test_recipe_name in recipes:
        recipe_data = recipes[test_recipe_name]
        if recipe_data.get('total_calories'):
            print("   ✓ Recipe loaded with calorie data")
            print(f"     Total Calories: {recipe_data['total_calories']} kcal")
        else:
            print("   ❌ Recipe loaded but calorie data missing")
            return False
    else:
        print("   ❌ Test recipe not found in loaded recipes")
        return False
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED!")
    print("="*60)
    print("\nCalorie tracking feature is working correctly.")
    print(f"Test recipe '{test_recipe_name}' has been added with calorie data.")
    return True

if __name__ == "__main__":
    test_calorie_estimation()

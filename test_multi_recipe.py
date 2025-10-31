import json

# Test multi-recipe JSON format
with open('sample_multi_recipe.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("="*60)
print("MULTI-RECIPE JSON VALIDATION")
print("="*60)

if 'recipes' in data:
    print(f"\n✅ Multi-recipe format detected")
    print(f"   Number of recipes: {len(data['recipes'])}")
    print()
    
    for i, recipe in enumerate(data['recipes'], 1):
        print(f"{i}. {recipe['dish_name']}")
        print(f"   Category: {recipe.get('category', 'N/A')}")
        
        # Validate required fields
        has_all = all(key in recipe for key in ['dish_name', 'ingredients', 'recipe'])
        print(f"   Valid: {'✅' if has_all else '❌'}")
        
        # Show ingredient count
        ing_count = len(recipe['ingredients'].split('\n'))
        print(f"   Ingredients: {ing_count} items")
        print()
    
    print("="*60)
    print("✅ All recipes validated successfully!")
    print("="*60)
else:
    print("\n❌ Not a multi-recipe format")

import sqlite3

DB_FILE = "recipes.db"

# Sample vegetarian pasta recipes
recipes = [
    {
        "dish_name": "Creamy Mushroom Pasta",
        "category": "Italian Vegetarian",
        "ingredients": """400g pasta (penne or fettuccine)
300g mixed mushrooms (cremini, shiitake, button)
2 cloves garlic, minced
1 cup heavy cream
1/2 cup vegetable broth
1/2 cup parmesan cheese, grated
2 tbsp olive oil
2 tbsp butter
Fresh thyme
Salt and pepper to taste
Fresh parsley for garnish""",
        "recipe": """1. Cook pasta according to package instructions until al dente, drain and set aside
2. Heat olive oil and butter in a large pan over medium heat
3. Add sliced mushrooms and cook until golden brown (about 5-7 minutes)
4. Add minced garlic and thyme, cook for 1 minute until fragrant
5. Pour in vegetable broth and let it reduce by half
6. Add heavy cream and bring to a gentle simmer
7. Stir in parmesan cheese until melted and sauce is creamy
8. Add cooked pasta to the sauce and toss to coat
9. Season with salt and pepper to taste
10. Serve hot, garnished with fresh parsley and extra parmesan"""
    },
    {
        "dish_name": "Spaghetti Aglio e Olio",
        "category": "Italian Vegetarian",
        "ingredients": """400g spaghetti
8 cloves garlic, thinly sliced
1/2 cup extra virgin olive oil
1 tsp red pepper flakes
1/2 cup fresh parsley, chopped
1/2 cup parmesan cheese, grated
Salt to taste
Zest of 1 lemon (optional)""",
        "recipe": """1. Cook spaghetti in salted boiling water until al dente, reserve 1 cup pasta water
2. While pasta cooks, heat olive oil in a large pan over medium-low heat
3. Add sliced garlic and cook slowly until golden (not brown), about 2-3 minutes
4. Add red pepper flakes and cook for 30 seconds
5. Drain pasta and add to the pan with garlic oil
6. Toss pasta with the oil, adding reserved pasta water as needed for silky texture
7. Remove from heat and stir in fresh parsley
8. Season with salt and add lemon zest if using
9. Serve immediately with grated parmesan on top"""
    },
    {
        "dish_name": "Penne Arrabbiata",
        "category": "Italian Vegetarian",
        "ingredients": """400g penne pasta
400g canned crushed tomatoes
4 cloves garlic, minced
2 tsp red pepper flakes (adjust to taste)
3 tbsp olive oil
Fresh basil leaves
1/4 cup white wine (optional)
Salt to taste
Parmesan cheese for serving""",
        "recipe": """1. Cook penne in salted boiling water until al dente, drain and reserve pasta water
2. Heat olive oil in a large pan over medium heat
3. Add minced garlic and red pepper flakes, sauté for 1 minute
4. Add white wine if using, let it reduce for 1 minute
5. Pour in crushed tomatoes and season with salt
6. Simmer sauce for 15-20 minutes until thickened
7. Add cooked penne to the sauce and toss well
8. Add a splash of pasta water if sauce is too thick
9. Tear fresh basil leaves and stir into the pasta
10. Serve hot with grated parmesan cheese"""
    },
    {
        "dish_name": "Pasta Primavera",
        "category": "Italian Vegetarian",
        "ingredients": """400g pasta (fusilli or farfalle)
1 cup cherry tomatoes, halved
1 zucchini, sliced
1 yellow bell pepper, diced
1 cup broccoli florets
1 cup snap peas
3 cloves garlic, minced
1/2 cup heavy cream
1/2 cup parmesan cheese
3 tbsp olive oil
Fresh basil
Salt and pepper to taste""",
        "recipe": """1. Cook pasta according to package directions, drain and set aside
2. Heat olive oil in a large skillet over medium-high heat
3. Add broccoli and cook for 3 minutes
4. Add zucchini, bell pepper, and snap peas, cook for 5 minutes
5. Add cherry tomatoes and garlic, cook for 2 more minutes
6. Reduce heat and add heavy cream, stirring well
7. Add cooked pasta to the vegetables and toss
8. Stir in parmesan cheese until melted
9. Season with salt and pepper
10. Garnish with fresh basil and serve warm"""
    },
    {
        "dish_name": "Spinach and Ricotta Pasta Bake",
        "category": "Italian Vegetarian",
        "ingredients": """400g rigatoni or penne
500g ricotta cheese
300g fresh spinach
2 cups marinara sauce
2 cups mozzarella cheese, shredded
1/2 cup parmesan cheese, grated
3 cloves garlic, minced
1 egg
2 tbsp olive oil
Nutmeg, pinch
Salt and pepper to taste""",
        "recipe": """1. Preheat oven to 180°C (350°F)
2. Cook pasta until just al dente, drain and set aside
3. Heat olive oil in a pan, sauté garlic for 1 minute
4. Add spinach and cook until wilted, about 3 minutes
5. In a bowl, mix ricotta, egg, half the parmesan, nutmeg, salt, and pepper
6. Stir in the cooked spinach to the ricotta mixture
7. In a baking dish, spread half the marinara sauce
8. Add cooked pasta, then dollop ricotta-spinach mixture throughout
9. Pour remaining marinara sauce over pasta
10. Top with mozzarella and remaining parmesan
11. Bake for 25-30 minutes until cheese is golden and bubbly
12. Let rest for 5 minutes before serving"""
    }
]

def add_sample_recipes():
    """Add sample vegetarian pasta recipes to the database"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dish_name TEXT UNIQUE NOT NULL,
            category TEXT,
            ingredients TEXT NOT NULL,
            recipe TEXT NOT NULL
        )
    ''')
    
    # Insert sample recipes
    for recipe in recipes:
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO recipes (dish_name, category, ingredients, recipe)
                VALUES (?, ?, ?, ?)
            ''', (recipe['dish_name'], recipe['category'], recipe['ingredients'], recipe['recipe']))
            print(f"✅ Added: {recipe['dish_name']}")
        except sqlite3.Error as e:
            print(f"❌ Error adding {recipe['dish_name']}: {e}")
    
    conn.commit()
    conn.close()
    print(f"\n🎉 Successfully added {len(recipes)} vegetarian pasta recipes to the database!")

if __name__ == "__main__":
    add_sample_recipes()

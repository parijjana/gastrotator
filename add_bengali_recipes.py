import sqlite3

DB_FILE = "recipes.db"

# Traditional Bengali dishes
recipes = [
    {
        "dish_name": "Shorshe Ilish",
        "category": "Bengali Non-Vegetarian",
        "ingredients": """4 pieces Hilsa fish (Ilish)
4 tbsp mustard seeds
2 green chilies, slit
1/2 tsp turmeric powder
1 tsp mustard oil
Salt to taste
1/2 tsp kalonji (nigella seeds)
Water as needed""",
        "recipe": """1. Soak mustard seeds in water for 15 minutes
2. Grind soaked mustard seeds with green chilies and a little water to make a smooth paste
3. Clean and wash the Hilsa fish pieces, marinate with salt and turmeric
4. Heat mustard oil in a pan until it smokes slightly, then reduce heat
5. Add kalonji seeds and let them crackle
6. Add the mustard paste and cook for 2 minutes, stirring constantly
7. Add water to make a gravy consistency
8. Add the marinated fish pieces gently
9. Cover and cook on low heat for 10-12 minutes
10. Add slit green chilies and cook for another 2 minutes
11. Serve hot with steamed rice"""
    },
    {
        "dish_name": "Aloo Posto",
        "category": "Bengali Vegetarian",
        "ingredients": """4 medium potatoes, cubed
3 tbsp poppy seeds (posto)
2 green chilies, slit
1/2 tsp turmeric powder
1 tsp mustard seeds
2 tbsp mustard oil
Salt to taste
1/2 tsp sugar
Water as needed""",
        "recipe": """1. Soak poppy seeds in warm water for 20 minutes
2. Grind the soaked poppy seeds with green chilies to make a fine paste
3. Heat mustard oil in a pan, add mustard seeds and let them splutter
4. Add cubed potatoes and turmeric powder, fry for 3-4 minutes
5. Add salt and a little water, cover and cook until potatoes are 80% done
6. Add the poppy seed paste and mix well
7. Add sugar and adjust salt
8. Cook uncovered for 5 minutes, stirring occasionally
9. Add a little water if the mixture is too dry
10. Serve hot with rice or roti"""
    },
    {
        "dish_name": "Chingri Malai Curry",
        "category": "Bengali Non-Vegetarian",
        "ingredients": """500g large prawns (chingri), cleaned and deveined
1 cup coconut milk
2 onions, finely sliced
2 tomatoes, chopped
1 tbsp ginger-garlic paste
2 bay leaves
4 green cardamoms
1 inch cinnamon stick
1/2 tsp turmeric powder
1 tsp red chili powder
1 tsp garam masala
3 tbsp mustard oil
Salt to taste
Sugar, a pinch""",
        "recipe": """1. Marinate prawns with turmeric and salt for 15 minutes
2. Heat mustard oil in a pan, fry prawns lightly and set aside
3. In the same oil, add bay leaves, cardamom, and cinnamon
4. Add sliced onions and fry until golden brown
5. Add ginger-garlic paste and sauté until raw smell disappears
6. Add chopped tomatoes, turmeric, and red chili powder
7. Cook until tomatoes are soft and oil separates
8. Add the fried prawns back to the pan
9. Pour coconut milk and add salt and sugar
10. Simmer for 5-7 minutes until gravy thickens
11. Sprinkle garam masala and mix well
12. Serve hot with steamed rice or luchi"""
    },
    {
        "dish_name": "Shukto",
        "category": "Bengali Vegetarian",
        "ingredients": """1 bitter gourd (karela), cubed
1 raw banana, cubed
1 potato, cubed
1 sweet potato, cubed
2 drumsticks, cut into pieces
1/2 cup radish, cubed
1 cup milk
2 tsp mustard paste
1 tsp ginger paste
1/2 tsp panch phoron
2 bay leaves
2 green chilies, slit
1/2 tsp turmeric powder
1 tsp sugar
2 tbsp ghee
Salt to taste""",
        "recipe": """1. Fry the cubed bitter gourd until slightly crispy, set aside
2. Heat ghee in a pan, add panch phoron and bay leaves
3. Add all vegetables except bitter gourd with turmeric and salt
4. Add a little water and cook covered until vegetables are 70% done
5. Add mustard paste, ginger paste, and green chilies
6. Add the fried bitter gourd pieces
7. Pour milk and bring to a gentle boil
8. Add sugar and adjust salt
9. Simmer for 5 minutes until vegetables are cooked and gravy thickens
10. Serve hot as the first course with rice"""
    },
    {
        "dish_name": "Kosha Mangsho",
        "category": "Bengali Non-Vegetarian",
        "ingredients": """1 kg mutton, cut into pieces
3 onions, finely sliced
2 tbsp ginger-garlic paste
2 tomatoes, chopped
1 cup yogurt, whisked
2 bay leaves
4 green cardamoms
4 cloves
1 inch cinnamon stick
2 tsp red chili powder
1 tsp turmeric powder
1 tsp cumin powder
1 tsp coriander powder
2 tsp garam masala
4 tbsp mustard oil
Salt to taste
Sugar, a pinch
Water as needed""",
        "recipe": """1. Marinate mutton with yogurt, turmeric, red chili powder, and salt for 30 minutes
2. Heat mustard oil until smoking, then reduce heat
3. Add bay leaves, cardamom, cloves, and cinnamon
4. Add sliced onions and fry until deep golden brown
5. Add ginger-garlic paste and sauté for 3-4 minutes
6. Add marinated mutton and cook on high heat for 10 minutes, stirring frequently
7. Add chopped tomatoes, cumin powder, and coriander powder
8. Cook until oil separates from the masala
9. Add hot water, cover and cook on low heat until mutton is tender (45-60 minutes)
10. When mutton is cooked, increase heat and reduce gravy to thick consistency
11. Add garam masala and sugar, mix well
12. Cook for another 5 minutes until the curry is thick and rich
13. Serve hot with luchi, paratha, or rice"""
    },
    {
        "dish_name": "Doi Maach",
        "category": "Bengali Non-Vegetarian",
        "ingredients": """500g fish (Rohu or Katla), cut into pieces
1 cup thick yogurt
2 onions, sliced
1 tbsp ginger paste
1 tbsp garlic paste
2 bay leaves
1/2 tsp turmeric powder
1 tsp red chili powder
1 tsp cumin powder
1/2 tsp garam masala
3 tbsp mustard oil
2 green chilies, slit
Salt to taste
Sugar, a pinch
Water as needed""",
        "recipe": """1. Marinate fish pieces with turmeric and salt for 15 minutes
2. Heat mustard oil in a pan and fry fish pieces lightly until golden, set aside
3. In the same oil, add bay leaves and sliced onions
4. Fry onions until golden brown
5. Add ginger and garlic paste, sauté for 2 minutes
6. Add turmeric, red chili powder, and cumin powder with a little water
7. Cook the masala until oil separates
8. Whisk yogurt with a little water and add to the pan
9. Stir continuously to prevent curdling
10. Add salt, sugar, and green chilies
11. Gently add the fried fish pieces
12. Cover and simmer for 10 minutes on low heat
13. Sprinkle garam masala and cook for 2 more minutes
14. Serve hot with steamed rice"""
    }
]

def add_bengali_recipes():
    """Add traditional Bengali recipes to the database"""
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
    
    # Insert Bengali recipes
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
    print(f"\n🎉 Successfully added {len(recipes)} traditional Bengali recipes to the database!")

if __name__ == "__main__":
    add_bengali_recipes()

# Database Migration Guide - Calorie Tracking

## For Existing Users

If you already have recipes in your database, this guide explains how the calorie tracking feature integrates with your existing data.

## What Happens Automatically

### 1. Database Migration ✅
When you run the app for the first time after the update:
```bash
python recipe_app.py
```

The app automatically:
- Creates the new `calories` table
- Does NOT modify existing recipes
- Does NOT delete any data
- Adds the table structure safely

**No manual migration needed!**

### 2. Existing Recipes
Your existing recipes are **completely safe** and will:
- ✅ Display normally
- ✅ Work in all features (search, export, etc.)
- ✅ Have calories calculated **on first view**

### 3. Backward Compatibility
The app is **fully backward compatible**:
- Recipes without calorie data: Work perfectly
- Recipes with calorie data: Display calories
- No breaking changes

## How It Works

### First Time Viewing a Recipe
```
You view "Pasta Primavera" (existing recipe)
    ↓
No calorie data found in database
    ↓
App automatically fetches from AI
    ↓
Calories saved to database
    ↓
Displayed with recipe
```

### Second Time Viewing
```
You view "Pasta Primavera" again
    ↓
Calorie data found in database
    ↓
Displayed instantly (no AI call)
```

## Migration Steps

### Step 1: Update the App
```bash
# Pull the latest changes (if using git)
git pull

# Or just ensure you have the updated recipe_app.py
```

### Step 2: Run the App
```bash
# Terminal mode
python recipe_app.py -t

# OR GUI mode
python recipe_app.py
```

The database will automatically upgrade!

### Step 3: Set API Key
To enable calorie tracking:
```bash
# Windows PowerShell
$env:GOOGLE_API_KEY="your-key-here"

# Linux/Mac
export GOOGLE_API_KEY="your-key-here"
```

Get your free key at: https://makersuite.google.com/app/apikey

### Step 4: Test
View any existing recipe and watch calories appear!

## Checking Migration Success

### Verify Table Created
```bash
python test_calorie_tracking.py
```

Look for:
```
1. Initializing database...
   ✓ Calories table exists
```

### Verify Recipes Still Work
```bash
python recipe_app.py -t
# Select option 1 (Random Recipe)
```

Your recipe should display normally!

## FAQ

### Q: Will my existing recipes be modified?
**A:** No, existing recipe data is untouched. Only new calorie data is added separately.

### Q: Do I need to recalculate calories for all recipes?
**A:** No! Calories are calculated automatically when you view each recipe. Lazy evaluation.

### Q: What if I don't want calorie tracking?
**A:** Just don't set the `GOOGLE_API_KEY`. Recipes will display without calorie info.

### Q: Can I delete calorie data?
**A:** Yes! Delete the recipe and it deletes associated calorie data (CASCADE).

### Q: Will this slow down my app?
**A:** 
- First view: +2-5 seconds (AI calculation)
- Cached views: No slowdown
- Very minimal impact

### Q: What about exported recipes?
**A:** 
- Exports work as before
- Calorie data is NOT included in JSON exports (future enhancement)
- Import still works normally

## Database Schema Changes

### Before
```sql
recipes
├── id
├── dish_name
├── category
├── ingredients
├── recipe
├── youtube_url
├── youtube_title
└── youtube_channel
```

### After
```sql
recipes                     calories
├── id                     ├── id
├── dish_name              ├── recipe_id (FK → recipes.id)
├── category               ├── total_calories
├── ingredients            ├── ingredient_calories
├── recipe                 └── created_at
├── youtube_url
├── youtube_title
└── youtube_channel
```

**Relationship:** One-to-one (recipes ↔ calories)

## Rollback (If Needed)

If you want to remove calorie tracking:

### Option 1: Keep data, disable features
Just don't set `GOOGLE_API_KEY`. Calories won't be calculated.

### Option 2: Remove table
```bash
sqlite3 recipes.db "DROP TABLE calories;"
```

**Warning:** This deletes all calorie data permanently!

### Option 3: Use old version
Keep the old `recipe_app.py` file (but you'll lose the feature).

## Performance Impact

### Disk Space
- Minimal: ~50-100 bytes per recipe
- Example: 100 recipes = ~5-10 KB

### Memory
- Negligible: Calorie data loaded with recipes
- No additional memory overhead

### Speed
- Recipe list: No change
- Recipe view (first time): +2-5 seconds
- Recipe view (cached): No change
- Search: No change
- Export: No change

## Best Practices

### 1. Gradual Migration
Don't need to calculate all calories at once:
- View recipes naturally
- Calories accumulate over time
- No rush!

### 2. Batch Processing (Optional)
Want all calories at once?
```python
from recipe_app import load_recipes, estimate_calories, save_calorie_data

recipes = load_recipes()
for dish_name, data in recipes.items():
    if not data.get('total_calories'):
        success, result = estimate_calories(
            dish_name, data['ingredients'], data['recipe']
        )
        if success:
            save_calorie_data(dish_name, 
                result['total_calories'], 
                result['ingredient_calories'])
            print(f"✓ {dish_name}")
```

### 3. API Key Management
Store in environment permanently:
```bash
# Add to ~/.bashrc or ~/.zshrc
echo 'export GOOGLE_API_KEY="your-key"' >> ~/.bashrc
source ~/.bashrc
```

## Troubleshooting Migration

### "Table calories already exists"
**This is fine!** Just means migration already ran.

### Recipes not displaying
**Check:**
1. Did old recipes load? `python -c "from recipe_app import load_recipes; print(len(load_recipes()))"`
2. Any error messages?

### Calories not appearing
**Check:**
1. Is API key set? `echo $GOOGLE_API_KEY`
2. Check error in terminal when viewing recipe

### Database locked
**Solution:**
1. Close all instances of the app
2. Try again

## Support

If you encounter issues:
1. Check `CALORIE_QUICKSTART.md` for setup
2. Run `test_calorie_tracking.py` for diagnostics
3. Check error messages in terminal

## Summary

✅ **Automatic migration** - No manual steps needed  
✅ **Backward compatible** - Existing recipes work fine  
✅ **Safe upgrade** - No data loss risk  
✅ **Lazy calculation** - Calories added on-demand  
✅ **Optional feature** - Works without API key  

**Your existing recipes are safe and will gain calorie tracking as you use them!**

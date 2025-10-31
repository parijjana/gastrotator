#!/usr/bin/env python
"""
Quick test to verify GUI components are working
"""
import sys
import sqlite3

def test_database():
    """Test if database has recipes"""
    try:
        conn = sqlite3.connect('recipes.db')
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM recipes')
        count = cursor.fetchone()[0]
        conn.close()
        print(f"✅ Database has {count} recipes")
        return count > 0
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def test_gui_imports():
    """Test if GUI components can be imported"""
    try:
        from pyforms.basewidget import BaseWidget
        from pyforms.controls import ControlText, ControlTextArea, ControlButton, ControlList
        print("✅ PyForms components imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def main():
    print("="*50)
    print("Recipe Manager GUI Component Test")
    print("="*50)
    
    # Test database
    db_ok = test_database()
    
    # Test imports
    imports_ok = test_gui_imports()
    
    if db_ok and imports_ok:
        print("\n✅ All components working!")
        print("\nTo test the GUI:")
        print("1. Run: python recipe_app.py")
        print("2. Click on a recipe in the list")
        print("3. Check if recipe details appear on the right")
        print("4. Try the random button")
        print("5. Test import/export buttons")
    else:
        print("\n❌ Some components have issues")
        if not db_ok:
            print("- Database needs recipes")
        if not imports_ok:
            print("- PyForms import failed")
    
    print("="*50)

if __name__ == "__main__":
    main()

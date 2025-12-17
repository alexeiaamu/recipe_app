"""Test script to verify validation and recipe management functionality"""

from utils.validation import (
    validate_unit, validate_amount, validate_ingredient_name,
    validate_recipe_name, validate_url, validate_category
)
from utils.recipe_manager import (
    load_recipes, save_recipes, add_recipe
)

def test_validation():
    """Test validation functions"""
    print("🧪 Testing Validation Functions...\n")
    
    # Test unit validation
    print("1. Unit Validation:")
    valid_units = ["g", "kg", "ml", "dl", "kpl", "rkl", "tl"]
    for unit in valid_units:
        is_valid, normalized, error = validate_unit(unit)
        print(f"   ✓ {unit}: {is_valid} -> {normalized}")
    
    is_valid, normalized, error = validate_unit("xyz")
    print(f"   ✗ xyz: {is_valid} -> {error}")
    
    # Test amount validation
    print("\n2. Amount Validation:")
    test_amounts = ["2.5", "1", "0.5", "-1", "abc"]
    for amt in test_amounts:
        is_valid, value, error = validate_amount(amt)
        if is_valid:
            print(f"   ✓ {amt}: {value}")
        else:
            print(f"   ✗ {amt}: {error}")
    
    # Test ingredient name validation
    print("\n3. Ingredient Name Validation:")
    test_names = ["sipuli", "a", "", "Valkosipulin Kynsi"]
    for name in test_names:
        is_valid, normalized, error = validate_ingredient_name(name)
        if is_valid:
            print(f"   ✓ '{name}': '{normalized}'")
        else:
            print(f"   ✗ '{name}': {error}")
    
    # Test recipe name validation
    print("\n4. Recipe Name Validation:")
    test_recipes = ["Tomato Soup", "AB", ""]
    for name in test_recipes:
        is_valid, error = validate_recipe_name(name)
        if is_valid:
            print(f"   ✓ '{name}'")
        else:
            print(f"   ✗ '{name}': {error}")
    
    # Test URL validation
    print("\n5. URL Validation:")
    test_urls = [
        "https://example.com/recipe",
        "http://test.fi/pasta",
        "example.com",
        ""
    ]
    for url in test_urls:
        is_valid, error = validate_url(url)
        if is_valid:
            print(f"   ✓ {url}")
        else:
            print(f"   ✗ {url}: {error}")
    
    print("\n✅ Validation tests complete!\n")

def test_recipe_management():
    """Test recipe management functions"""
    print("🧪 Testing Recipe Management...\n")
    
    # Test loading (should return empty list if no file)
    print("1. Loading recipes:")
    recipes = load_recipes()
    print(f"   Found {len(recipes)} recipes")
    
    # Test adding a recipe
    print("\n2. Adding test recipe:")
    test_recipe = {
        "name": "Test Recipe",
        "url": "https://example.com/test",
        "category": "Test Category",
        "ingredients": [
            {"item": "test ingredient", "amount": 100, "unit": "g"},
            {"item": "another test", "amount": 2, "unit": "kpl"}
        ]
    }
    
    success, error = add_recipe(test_recipe)
    if success:
        print(f"   ✓ Recipe added successfully!")
    else:
        print(f"   ✗ Failed to add recipe: {error}")
    
    # Test loading again
    print("\n3. Reloading recipes:")
    recipes = load_recipes()
    print(f"   Found {len(recipes)} recipes")
    if recipes:
        print(f"   First recipe: {recipes[0]['name']}")
    
    print("\n✅ Recipe management tests complete!\n")

def main():
    """Run all tests"""
    print("=" * 60)
    print("RECIPE APP - VALIDATION & MANAGEMENT TESTS")
    print("=" * 60 + "\n")
    
    test_validation()
    test_recipe_management()
    
    print("=" * 60)
    print("ALL TESTS COMPLETE!")
    print("=" * 60)

if __name__ == "__main__":
    main()

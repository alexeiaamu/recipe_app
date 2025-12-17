"""Recipe management utilities"""
import json
import os
from pathlib import Path

STORAGE_DIR = Path("storage/data")
RECIPES_FILE = STORAGE_DIR / "recipes.json"

def ensure_storage_exists():
    """Create storage directory if it doesn't exist"""
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)

def load_recipes():
    """
    Load all recipes from storage
    
    Returns:
        list: List of recipe dictionaries
    """
    ensure_storage_exists()
    
    if not RECIPES_FILE.exists():
        return []
    
    try:
        with open(RECIPES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_recipes(recipes):
    """
    Save recipes to storage
    
    Args:
        recipes: List of recipe dictionaries
        
    Returns:
        bool: True if successful, False otherwise
    """
    ensure_storage_exists()
    
    try:
        with open(RECIPES_FILE, 'w', encoding='utf-8') as f:
            json.dump(recipes, f, ensure_ascii=False, indent=2)
        return True
    except IOError:
        return False

def add_recipe(recipe):
    """
    Add a new recipe
    
    Args:
        recipe: Recipe dictionary with keys: name, url, category, ingredients
        
    Returns:
        tuple: (success, error_message)
    """
    recipes = load_recipes()
    
    # Check for duplicate name
    if any(r["name"].lower() == recipe["name"].lower() for r in recipes):
        return False, "A recipe with this name already exists"
    
    recipes.append(recipe)
    
    if save_recipes(recipes):
        return True, ""
    else:
        return False, "Failed to save recipe to storage"
    
def delete_recipe(recipe_name):
    """
    Delete a recipe by name
    
    Args:
        recipe_name: Name of the recipe to delete
        
    Returns:
        tuple: (success, error_message)
    """
    recipes = load_recipes()
    
    # Find and remove the recipe
    original_count = len(recipes)
    recipes = [r for r in recipes if r["name"].lower() != recipe_name.lower()]
    
    if len(recipes) == original_count:
        return False, "Recipe not found"
    
    if save_recipes(recipes):
        return True, ""
    else:
        return False, "Failed to save changes"
    
def update_recipe(old_name, updated_recipe):
    """
    Update an existing recipe
    
    Args:
        old_name: Original recipe name
        updated_recipe: Updated recipe dictionary
        
    Returns:
        tuple: (success, error_message)
    """
    recipes = load_recipes()
    
    # Check if new name conflicts with another recipe (if name changed)
    if old_name.lower() != updated_recipe["name"].lower():
        if any(r["name"].lower() == updated_recipe["name"].lower() for r in recipes):
            return False, "A recipe with this name already exists"
    
    # Find and update the recipe
    found = False
    for i, recipe in enumerate(recipes):
        if recipe["name"].lower() == old_name.lower():
            recipes[i] = updated_recipe
            found = True
            break
    
    if not found:
        return False, "Recipe not found"
    
    if save_recipes(recipes):
        return True, ""
    else:
        return False, "Failed to save changes"


def get_all_recipes():
    """
    Get all recipes from storage
    
    Returns:
        list: List of all recipes
    """
    return load_recipes()

def get_existing_ingredients(all_recipes):
    """
    Get a set of all unique ingredient names from existing recipes
    
    Args:
        all_recipes: List of all recipe dictionaries
        
    Returns:
        set: Set of normalized ingredient names
    """
    ingredients = set()
    for recipe in all_recipes:
        for ing in recipe.get("ingredients", []):
            ingredients.add(ing["item"].lower().strip())
    return ingredients

def get_existing_categories(all_recipes):
    """
    Get a set of all unique categories from existing recipes
    
    Args:
        all_recipes: List of all recipe dictionaries
        
    Returns:
        set: Set of category names
    """
    categories = set()
    for recipe in all_recipes:
        category = recipe.get("category", "")
        if category:
            categories.add(category)
    return categories

def rename_category(old_category, new_category):
    """
    Rename a category across all recipes
    
    Args:
        old_category: Current category name
        new_category: New category name
        
    Returns:
        tuple: (success, error_message, affected_count)
    """
    recipes = load_recipes()
    
    # Validate new category name
    if not new_category or not new_category.strip():
        return False, "Category name cannot be empty", 0
    
    new_category = new_category.strip()
    
    # Check if new category already exists (case-insensitive)
    existing_categories = {r["category"].lower() for r in recipes}
    if new_category.lower() in existing_categories and new_category.lower() != old_category.lower():
        return False, "A category with this name already exists", 0
    
    # Update all recipes with this category
    affected_count = 0
    for recipe in recipes:
        if recipe["category"].lower() == old_category.lower():
            recipe["category"] = new_category
            affected_count += 1
    
    if affected_count == 0:
        return False, "Category not found", 0
    
    if save_recipes(recipes):
        return True, "", affected_count
    else:
        return False, "Failed to save changes", 0

def delete_category(category_name, move_to_category=None):
    """
    Delete a category and optionally move recipes to another category
    
    Args:
        category_name: Category to delete
        move_to_category: Optional category to move recipes to (default: "Other")
        
    Returns:
        tuple: (success, error_message, affected_count)
    """
    recipes = load_recipes()
    
    if move_to_category is None:
        move_to_category = "Other"
    
    move_to_category = move_to_category.strip()
    
    # Find all recipes in this category
    affected_count = 0
    for recipe in recipes:
        if recipe["category"].lower() == category_name.lower():
            recipe["category"] = move_to_category
            affected_count += 1
    
    if affected_count == 0:
        return False, "Category not found", 0
    
    if save_recipes(recipes):
        return True, "", affected_count
    else:
        return False, "Failed to save changes", 0

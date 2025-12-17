"""Validation utilities for recipe inputs"""

# Standard measurement units used in the recipe app
VALID_UNITS = [
    "g",      # grams
    "kg",     # kilograms
    "ml",     # milliliters
    "dl",     # deciliters
    "l",      # liters
    "kpl",    # pieces (kappale)
    "rkl",    # tablespoon (ruokalusikallinen)
    "tl",     # teaspoon (teelusikallinen)
    "tlk",    # can (tölkki)
    "prk",    # package (pakkaus)
    "pkt",    # packet
    "rs",     # bag (rassia)
    "ruukku", # pot
]

def get_valid_units():
    """Return list of valid measurement units"""
    return VALID_UNITS.copy()

def validate_unit(unit):
    """
    Validate if a unit is in the allowed list
    
    Args:
        unit: Unit string to validate
        
    Returns:
        tuple: (is_valid, normalized_unit, error_message)
    """
    if not unit or not unit.strip():
        return False, "", "Unit cannot be empty"
    
    normalized = unit.strip().lower()
    
    if normalized in VALID_UNITS:
        return True, normalized, ""
    
    # Suggest closest match
    suggestions = [u for u in VALID_UNITS if u.startswith(normalized[0])]
    if suggestions:
        return False, "", f"Invalid unit. Did you mean: {', '.join(suggestions[:3])}?"
    
    return False, "", f"Invalid unit. Valid units are: {', '.join(VALID_UNITS)}"

def validate_amount(amount_str):
    """
    Validate if amount is a valid positive number
    
    Args:
        amount_str: Amount as string
        
    Returns:
        tuple: (is_valid, amount_float, error_message)
    """
    if not amount_str or not str(amount_str).strip():
        return False, 0, "Amount cannot be empty"
    
    try:
        amount = float(str(amount_str).strip().replace(',', '.'))
        if amount <= 0:
            return False, 0, "Amount must be greater than 0"
        return True, amount, ""
    except ValueError:
        return False, 0, "Amount must be a valid number"

def normalize_ingredient_name(name):
    """
    Normalize ingredient name for consistency
    
    Args:
        name: Ingredient name
        
    Returns:
        str: Normalized name (lowercase, trimmed)
    """
    if not name:
        return ""
    return name.strip().lower()

def validate_ingredient_name(name):
    """
    Validate ingredient name
    
    Args:
        name: Ingredient name to validate
        
    Returns:
        tuple: (is_valid, normalized_name, error_message)
    """
    if not name or not name.strip():
        return False, "", "Ingredient name cannot be empty"
    
    normalized = normalize_ingredient_name(name)
    
    if len(normalized) < 2:
        return False, "", "Ingredient name must be at least 2 characters"
    
    return True, normalized, ""

def validate_recipe_name(name):
    """
    Validate recipe name
    
    Args:
        name: Recipe name to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not name or not name.strip():
        return False, "Recipe name cannot be empty"
    
    if len(name.strip()) < 3:
        return False, "Recipe name must be at least 3 characters"
    
    return True, ""

def validate_url(url):
    """
    Validate recipe URL (basic validation)
    
    Args:
        url: URL to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not url or not url.strip():
        return False, "URL cannot be empty"
    
    url = url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        return False, "URL must start with http:// or https://"
    
    return True, ""

def validate_category(category):
    """
    Validate category name
    
    Args:
        category: Category name to validate
        
    Returns:
        tuple: (is_valid, error_message)
    """
    if not category or not category.strip():
        return False, "Category cannot be empty"
    
    if len(category.strip()) < 3:
        return False, "Category must be at least 3 characters"
    
    return True, ""

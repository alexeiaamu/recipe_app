import flet as ft
from utils.validation import (
    validate_recipe_name, validate_url, validate_category,
    validate_ingredient_name, validate_amount, validate_unit,
    get_valid_units
)
from utils.recipe_manager import update_recipe, delete_recipe, get_existing_ingredients, get_existing_categories
from pages.add_recipe_page import create_add_recipe_page

def create_edit_recipe_page(page: ft.Page, recipe, all_recipes, on_recipe_updated, on_back):
    """
    Create the edit recipe page with pre-filled data
    
    Args:
        page: Flet page object
        recipe: Recipe to edit
        all_recipes: List of all existing recipes
        on_recipe_updated: Callback when recipe is updated
        on_back: Callback to navigate back
        
    Returns:
        tuple: (content, original_name)
    """
    original_name = recipe["name"]
    
    # Get existing data for suggestions
    existing_ingredients = sorted(get_existing_ingredients(all_recipes))
    existing_categories = sorted(get_existing_categories(all_recipes))
    
    # Recipe fields - pre-filled
    recipe_name_field = ft.TextField(
        label="Recipe Name *",
        hint_text="e.g., Mustapapu-bataattipata",
        width=400,
        value=recipe["name"],
        autofocus=True
    )
    
    recipe_url_field = ft.TextField(
        label="Recipe URL *",
        hint_text="https://...",
        width=400,
        value=recipe["url"]
    )
    
    category_dropdown = ft.Dropdown(
        label="Category *",
        hint_text="Select or type new category",
        width=400,
        options=[ft.dropdown.Option(cat) for cat in existing_categories],
        value=recipe["category"]
    )
    
    # Ingredient list
    ingredients_list = []
    ingredients_column = ft.Column([], spacing=10)
    
    def create_ingredient_row(index=None, initial_data=None):
        """Create a row for ingredient input"""
        ingredient_data = initial_data or {"item": "", "amount": "", "unit": ""}
        
        name_field = ft.TextField(
            label="Ingredient",
            hint_text="e.g., sipuli",
            width=200,
            value=ingredient_data["item"]
        )
        
        if existing_ingredients:
            name_field.autocomplete = existing_ingredients[:50]
        
        amount_field = ft.TextField(
            label="Amount",
            hint_text="e.g., 2.5",
            width=100,
            value=str(ingredient_data["amount"]) if ingredient_data["amount"] else "",
            keyboard_type=ft.KeyboardType.NUMBER
        )
        
        unit_dropdown = ft.Dropdown(
            label="Unit",
            width=120,
            options=[ft.dropdown.Option(unit) for unit in get_valid_units()],
            value=ingredient_data["unit"] if ingredient_data["unit"] else None
        )
        
        def remove_ingredient(e):
            """Remove this ingredient row"""
            if len(ingredients_list) > 1:
                ingredients_list.remove(row_data)
                update_ingredients_display()
        
        remove_btn = ft.IconButton(
            icon=ft.Icons.DELETE,
            icon_color=ft.Colors.RED_400,
            tooltip="Remove ingredient",
            on_click=remove_ingredient
        )
        
        row_data = {
            "name": name_field,
            "amount": amount_field,
            "unit": unit_dropdown,
            "remove_btn": remove_btn
        }
        
        if index is not None:
            ingredients_list[index] = row_data
        else:
            ingredients_list.append(row_data)
        
        return ft.Row([
            ft.Text(f"{len(ingredients_list)}.", width=30),
            name_field,
            amount_field,
            unit_dropdown,
            remove_btn
        ], alignment=ft.MainAxisAlignment.START)
    
    def update_ingredients_display():
        """Update the ingredients column display"""
        ingredients_column.controls.clear()
        for i, ing_data in enumerate(ingredients_list):
            row = ft.Row([
                ft.Text(f"{i+1}.", width=30),
                ing_data["name"],
                ing_data["amount"],
                ing_data["unit"],
                ing_data["remove_btn"]
            ], alignment=ft.MainAxisAlignment.START)
            ingredients_column.controls.append(row)
        page.update()
    
    def add_ingredient_row(e):
        """Add a new ingredient row"""
        create_ingredient_row()
        update_ingredients_display()
    
    # Pre-populate with existing ingredients
    for ing in recipe["ingredients"]:
        create_ingredient_row(initial_data=ing)
    update_ingredients_display()
    
    # Error/success display
    error_text = ft.Text("", color=ft.Colors.RED_400, size=14)
    success_text = ft.Text("", color=ft.Colors.GREEN_400, size=14)
    
    def show_error(message):
        error_text.value = message
        success_text.value = ""
        page.update()
    
    def show_success(message):
        success_text.value = message
        error_text.value = ""
        page.update()
    
    def clear_messages():
        error_text.value = ""
        success_text.value = ""
        page.update()
    
    def validate_and_update(e):
        """Validate all inputs and update recipe"""
        clear_messages()
        
        # Validate recipe name
        is_valid, error = validate_recipe_name(recipe_name_field.value)
        if not is_valid:
            show_error(f"Recipe name: {error}")
            return
        
        # Validate URL
        is_valid, error = validate_url(recipe_url_field.value)
        if not is_valid:
            show_error(f"URL: {error}")
            return
        
        # Validate category
        is_valid, error = validate_category(category_dropdown.value)
        if not is_valid:
            show_error(f"Category: {error}")
            return
        
        # Validate ingredients
        if not ingredients_list:
            show_error("Please add at least one ingredient")
            return
        
        validated_ingredients = []
        for i, ing_data in enumerate(ingredients_list):
            # Validate ingredient name
            is_valid, normalized_name, error = validate_ingredient_name(
                ing_data["name"].value
            )
            if not is_valid:
                show_error(f"Ingredient {i+1} name: {error}")
                return
            
            # Validate amount
            is_valid, amount, error = validate_amount(ing_data["amount"].value)
            if not is_valid:
                show_error(f"Ingredient {i+1} amount: {error}")
                return
            
            # Validate unit
            is_valid, normalized_unit, error = validate_unit(ing_data["unit"].value)
            if not is_valid:
                show_error(f"Ingredient {i+1} unit: {error}")
                return
            
            validated_ingredients.append({
                "item": normalized_name,
                "amount": amount,
                "unit": normalized_unit
            })
        
        # Create updated recipe object
        updated_recipe = {
            "name": recipe_name_field.value.strip(),
            "url": recipe_url_field.value.strip(),
            "category": category_dropdown.value.strip(),
            "ingredients": validated_ingredients
        }
        
        # Update recipe
        success, error = update_recipe(original_name, updated_recipe)
        if success:
            show_success(f"✓ Recipe '{updated_recipe['name']}' updated successfully!")
            
            # Notify parent
            if on_recipe_updated:
                on_recipe_updated(updated_recipe)
            
            # Navigate back after short delay
            import time
            page.update()
            time.sleep(1)
            on_back(None)
        else:
            show_error(f"Failed to update recipe: {error}")
    
    def confirm_delete(e):
        """Show delete confirmation dialog"""
        def delete_confirmed(e):
            success, error = delete_recipe(original_name)
            if success:
                page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"✓ Recipe '{original_name}' deleted!"),
                    bgcolor=ft.Colors.GREEN_400
                )
                page.snack_bar.open = True
                dialog.open = False
                page.update()
                on_back(e)
            else:
                page.snack_bar = ft.SnackBar(
                    content=ft.Text(f"Failed to delete: {error}"),
                    bgcolor=ft.Colors.RED_400
                )
                page.snack_bar.open = True
                dialog.open = False
                page.update()
        
        def cancel_delete(e):
            dialog.open = False
            page.update()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Delete Recipe?"),
            content=ft.Text(f"Are you sure you want to delete '{recipe['name']}'? This cannot be undone."),
            actions=[
                ft.TextButton("Cancel", on_click=cancel_delete),
                ft.TextButton("Delete", on_click=delete_confirmed),
            ],
        )
        page.overlay.append(dialog)
        dialog.open = True
        page.update()
    
    # Build the page
    content = ft.Column([
        ft.Container(height=10),
        ft.Text(f"Edit Recipe: {recipe['name']}", size=28, weight=ft.FontWeight.BOLD),
        ft.Divider(height=20),
        
        # Recipe information section
        ft.Text("Recipe Information", size=20, weight=ft.FontWeight.W_500),
        recipe_name_field,
        recipe_url_field,
        category_dropdown,
        
        ft.Container(height=20),
        
        # Ingredients section
        ft.Row([
            ft.Text("Ingredients", size=20, weight=ft.FontWeight.W_500),
            ft.IconButton(
                icon=ft.Icons.ADD_CIRCLE,
                icon_color=ft.Colors.GREEN,
                tooltip="Add ingredient",
                on_click=add_ingredient_row
            )
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        
        ft.Container(
            content=ft.Column([
                ingredients_column
            ], scroll=ft.ScrollMode.AUTO),
            bgcolor=ft.Colors.GREY_100,
            border_radius=10,
            padding=15,
            height=300
        ),
        
        ft.Container(height=10),
        
        # Validation info
        ft.ExpansionTile(
            title=ft.Text("Valid Units Reference", size=14),
            controls=[
                ft.Text(
                    "Allowed units: " + ", ".join(get_valid_units()),
                    size=12,
                    color=ft.Colors.GREY_700
                )
            ],
            initially_expanded=False
        ),
        
        ft.Container(height=10),
        
        # Messages
        error_text,
        success_text,
        
        ft.Container(height=10),
        
        # Action buttons
        ft.Row([
            ft.ElevatedButton(
                "Update Recipe",
                icon=ft.Icons.UPDATE,
                on_click=validate_and_update,
                bgcolor=ft.Colors.BLUE_400,
                color=ft.Colors.WHITE
            ),
            ft.OutlinedButton(
                "Delete Recipe",
                icon=ft.Icons.DELETE,
                on_click=confirm_delete,
                icon_color=ft.Colors.RED
            )
        ], spacing=10)
        
    ], scroll=ft.ScrollMode.AUTO, expand=True)
    
    return content, original_name
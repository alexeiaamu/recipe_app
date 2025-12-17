import flet as ft
import os
from utils.recipe_manager import get_all_recipes
from pages.add_recipe_page import create_add_recipe_page
from pages.edit_recipe_page import create_edit_recipe_page
from pages.category_manager_dialog import create_category_manager_dialog

ANDROID_HOME = os.getenv("ANDROID_HOME")

def main(page: ft.Page):
    page.title = "Recipe Shopping List"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    
    # Load all recipes
    recipes = get_all_recipes()

    # Store selected recipes
    selected_recipes = {}

    recipe_checkboxes = {}
    
    # Page state
    current_page = ft.Ref[ft.Column]()

    def refresh_recipes():
        """Reload recipes from storage"""
        nonlocal recipes
        recipes = get_all_recipes()
        return recipes
    
    def get_categories():
        """Dynamically get all unique categories from recipes"""
        categories = {}
        for recipe in recipes:
            category = recipe.get("category", "Other")
            if category not in categories:
                categories[category] = []
            categories[category].append(recipe)
        return categories
    
    def aggregate_ingredients():
        """Combine ingredients from all selected recipes"""
        aggregated = {}
        for recipe_name in selected_recipes.values():
            recipe = next(r for r in recipes if r["name"] == recipe_name)
            for ing in recipe["ingredients"]:
                key = f"{ing['item']}_{ing['unit']}"
                if key in aggregated:
                    aggregated[key]["amount"] += ing["amount"]
                else:
                    aggregated[key] = ing.copy()
        return list(aggregated.values())
    
    def open_recipe(url):
        """Open recipe URL in browser"""
        page.launch_url(url)
    
    def update_shopping_list():
        """Update the shopping list display"""
        ingredients = aggregate_ingredients()
        shopping_list.controls.clear()
        
        if not ingredients:
            shopping_list.controls.append(
                ft.Text("Select recipes to see your shopping list", 
                       size=16, color=ft.Colors.GREY_600, italic=True)
            )
        else:
            # Add selected recipes section
            shopping_list.controls.append(
                ft.Text("Recipes Selected", size=18, weight=ft.FontWeight.W_500)
            )
            shopping_list.controls.append(ft.Divider(height=10))
            
            for recipe_name in selected_recipes.keys():
                shopping_list.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.RESTAURANT, color=ft.Colors.ORANGE),
                        title=ft.Text(recipe_name, weight=ft.FontWeight.W_400),
                        dense=True
                    )
                )
            
            shopping_list.controls.append(ft.Divider(height=20))
            shopping_list.controls.append(
                ft.Text("Shopping List", size=18, weight=ft.FontWeight.W_500)
            )
            shopping_list.controls.append(ft.Divider(height=10))
            
            # Add ingredients
            for ing in ingredients:
                shopping_list.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.SHOPPING_BASKET, color=ft.Colors.GREEN),
                        title=ft.Text(ing["item"].title(), selectable=True),
                        subtitle=ft.Text(f"{ing['amount']} {ing['unit']}", selectable=True),
                    )
                )
        page.update()
    
    def recipe_selected(e, recipe):
        """Handle recipe selection"""
        if e.control.value:
            selected_recipes[recipe["name"]] = recipe["name"]
        else:
            selected_recipes.pop(recipe["name"], None)
        update_shopping_list()

    def unselect_all_recipes(e):
        """Unselect all recipes"""
        selected_recipes.clear()
        for checkbox in recipe_checkboxes.values():
            checkbox.value = False
        update_shopping_list()
    
    def navigate_to_add_recipe(e):
        """Navigate to add recipe page"""
        def on_recipe_added(new_recipe):
            """Callback when a recipe is added"""
            page.snack_bar = ft.SnackBar(
                content=ft.Text(f"✓ Recipe '{new_recipe['name']}' added!"),
                bgcolor=ft.Colors.GREEN_400
            )
            page.snack_bar.open = True
        
        add_recipe_content = create_add_recipe_page(
            page, 
            refresh_recipes(),
            on_recipe_added
        )
        
        # Build add recipe page with navigation
        page.controls.clear()
        page.add(
            ft.Column([
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK,
                        tooltip="Back to recipes",
                        on_click=navigate_to_main
                    ),
                    ft.Text("Add Recipe", size=20, weight=ft.FontWeight.W_500)
                ]),
                ft.Divider(height=10),
                add_recipe_content
            ], expand=True, scroll=ft.ScrollMode.AUTO)
        )
        page.update()
    
    def navigate_to_main(e):
        """Navigate back to main page"""
        # Refresh recipes list
        nonlocal recipes
        recipes = refresh_recipes()
        
        # Rebuild main page
        build_main_page()
        page.update()
    
    def copy_to_clipboard(e):
        ingredients = aggregate_ingredients()
        if not ingredients:
            page.snack_bar = ft.SnackBar(
                content=ft.Text("No recipes selected!"),
                bgcolor=ft.Colors.RED_400
            )
            page.snack_bar.open = True
            page.update()
            return

        # Build shopping list text
        content = "SHOPPING LIST\n" + "="*30 + "\n\n"
        for ing in ingredients:
            content += f"• {ing['amount']} {ing['unit']} {ing['item']}\n"
        
        content += "\nRECIPES SELECTED\n" + "="*30 + "\n\n"
        for recipe_name in selected_recipes.keys():
            content += f"{recipe_name}\n"

        # Copy directly
        page.set_clipboard(content)
        page.snack_bar = ft.SnackBar(
            content=ft.Text("✓ Copied to clipboard!"),
            bgcolor=ft.Colors.GREEN_400
        )
        page.snack_bar.open = True
        page.update()
    
    def create_recipe_card(recipe):
        """Create a recipe card"""
        # Create checkbox and store reference
        checkbox = ft.Checkbox(
            label="Add to list",
            on_change=lambda e, r=recipe: recipe_selected(e, r)
        )
        recipe_checkboxes[recipe["name"]] = checkbox
        
        def navigate_to_edit(e, recipe_to_edit):
            """Navigate to edit recipe page"""
            edit_content, original_name = create_edit_recipe_page(
                page,
                recipe_to_edit,
                refresh_recipes(),
                lambda updated: on_recipe_updated(original_name, updated),
                navigate_to_main
            )
            
            # Build edit recipe page with navigation
            page.controls.clear()
            page.add(
                ft.Column([
                    ft.Row([
                        ft.IconButton(
                            icon=ft.Icons.ARROW_BACK,
                            tooltip="Back to recipes",
                            on_click=navigate_to_main
                        ),
                        ft.Text(f"Edit: {recipe_to_edit['name']}", size=20, weight=ft.FontWeight.W_500)
                    ]),
                    ft.Divider(height=10),
                    edit_content
                ], expand=True, scroll=ft.ScrollMode.AUTO)
            )
            page.update()
        
        return ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.ListTile(
                        leading=ft.Icon(ft.Icons.RESTAURANT_MENU, color=ft.Colors.ORANGE),
                        title=ft.Text(recipe["name"], weight=ft.FontWeight.BOLD),
                        subtitle=ft.Text(f"{len(recipe['ingredients'])} ingredients"),
                    ),
                    ft.Row([
                        checkbox,
                        ft.TextButton(
                            "View Recipe",
                            icon=ft.Icons.OPEN_IN_NEW,
                            on_click=lambda e, url=recipe["url"]: open_recipe(url)
                        ),
                        ft.IconButton(
                            icon=ft.Icons.EDIT,
                            icon_color=ft.Colors.BLUE,
                            tooltip="Edit recipe",
                            on_click=lambda e, r=recipe: navigate_to_edit(e, r)
                        )
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                ]),
                padding=10
            )
        )
    def on_recipe_updated(old_name, updated_recipe):
        """Callback when recipe is updated"""
        page.snack_bar = ft.SnackBar(
            content=ft.Text(f"✓ Recipe '{updated_recipe['name']}' updated!"),
            bgcolor=ft.Colors.GREEN_400
        )
        page.snack_bar.open = True
    
    # Shopping list section
    shopping_list = ft.Column([
        ft.Text("Select recipes to see your shopping list", 
               size=16, color=ft.Colors.GREY_600, italic=True)
    ])

    def open_category_manager(e):
        """Open category manager dialog"""
        def on_categories_changed():
            nonlocal recipes
            recipes = refresh_recipes()
            build_main_page()
        
        dialog = create_category_manager_dialog(page, on_categories_changed)
        page.overlay.append(dialog)
        dialog.open = True
        page.update()

    def build_main_page():
        """Build the main recipe page"""
        # Clear existing checkboxes
        recipe_checkboxes.clear()
        selected_recipes.clear()
        
        # Recreate category sections with fresh data
        categories = get_categories()
        category_sections = []
        
        for category_name, category_recipes in sorted(categories.items()):
            recipe_cards = [create_recipe_card(recipe) for recipe in category_recipes]
            
            expansion_tile = ft.ExpansionTile(
                title=ft.Text(category_name, size=18, weight=ft.FontWeight.W_500),
                subtitle=ft.Text(f"{len(category_recipes)} recipes"),
                leading=ft.Icon(ft.Icons.CATEGORY),
                controls=[ft.Column(recipe_cards, spacing=10)],
                initially_expanded=False
            )
            category_sections.append(expansion_tile)
        
        # Clear and rebuild page
        page.controls.clear()
        page.add(
            ft.Column([
                # Header with navigation
                ft.Row([
                    ft.Text("My Recipes", size=28, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.IconButton(
                            icon=ft.Icons.CATEGORY,
                            icon_color=ft.Colors.PURPLE,
                            icon_size=32,
                            tooltip="Manage categories",
                            on_click=open_category_manager
                        ),
                        ft.IconButton(
                            icon=ft.Icons.ADD_CIRCLE,
                            icon_color=ft.Colors.GREEN,
                            icon_size=32,
                            tooltip="Add new recipe",
                            on_click=navigate_to_add_recipe
                        )
                    ])
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),

                # Recipe count info
                ft.Text(
                    f"Total recipes: {len(recipes)}", 
                    size=14, 
                    color=ft.Colors.GREY_600
                ),
                
                ft.Divider(height=10),
                
                # Recipe categories
                ft.Text("Available Recipes", size=20, weight=ft.FontWeight.W_500),
                ft.Column(category_sections, spacing=5),
                
                ft.Divider(height=30),
                
                # Shopping list section
                ft.Row([
                    ft.Text("Shopping List", size=20, weight=ft.FontWeight.W_500),
                    ft.IconButton(
                        icon=ft.Icons.CONTENT_COPY,
                        tooltip="Copy list to clipboard",
                        on_click=copy_to_clipboard,
                        bgcolor=ft.Colors.BLUE,
                        icon_color=ft.Colors.WHITE
                    )
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN), 

                ft.Container(
                    content=ft.Column([shopping_list], scroll=ft.ScrollMode.AUTO),
                    bgcolor=ft.Colors.GREY_100,
                    border_radius=10,
                    padding=15,
                    height=400
                )
            ], scroll=ft.ScrollMode.AUTO, expand=True),
            ft.Divider(height=10),
            
            ft.Button("Unselect All Recipes", 
                      on_click=unselect_all_recipes,
                      bgcolor=ft.Colors.RED_400,
                      color=ft.Colors.WHITE)
        )
        update_shopping_list()
    
    # Build initial page
    build_main_page()

ft.app(target=main)
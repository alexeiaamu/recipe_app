"""Category management dialog"""
import flet as ft
from utils.recipe_manager import (
    get_existing_categories, 
    rename_category, 
    delete_category,
    get_all_recipes
)

def create_category_manager_dialog(page: ft.Page, on_categories_changed):
    """
    Create a dialog for managing categories
    
    Args:
        page: Flet page object
        on_categories_changed: Callback when categories are modified
        
    Returns:
        ft.AlertDialog: The category manager dialog
    """
    
    all_recipes = get_all_recipes()
    categories_with_counts = {}
    
    # Get categories with recipe counts
    for recipe in all_recipes:
        cat = recipe["category"]
        categories_with_counts[cat] = categories_with_counts.get(cat, 0) + 1
    
    selected_category = ft.Ref[str]()
    category_list = ft.Column([], spacing=5)
    status_text = ft.Text("", size=12)
    
    def refresh_category_list():
        """Refresh the category list display"""
        all_recipes = get_all_recipes()
        categories_with_counts.clear()
        
        for recipe in all_recipes:
            cat = recipe["category"]
            categories_with_counts[cat] = categories_with_counts.get(cat, 0) + 1
        
        category_list.controls.clear()
        
        for cat, count in sorted(categories_with_counts.items()):
            is_selected = selected_category.current == cat
            
            category_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(cat, size=16, weight=ft.FontWeight.W_500),
                            ft.Text(f"{count} recipes", size=12, color=ft.Colors.GREY_600)
                        ], spacing=2)
                    ], spacing=10),
                    bgcolor=ft.Colors.BLUE_50 if is_selected else None,
                    border_radius=5,
                    padding=10,
                    on_click=lambda e, c=cat: select_category(c)
                )
            )
        
        page.update()
    
    def select_category(category):
        """Select a category"""
        selected_category.current = category
        refresh_category_list()
    
    def show_status(message, is_error=False):
        """Show status message"""
        status_text.value = message
        status_text.color = ft.Colors.RED_400 if is_error else ft.Colors.GREEN_400
        page.update()
    
    def handle_rename(e):
        """Handle category rename"""
        if not selected_category.current:
            show_status("Please select a category to rename", True)
            return
        
        new_name_field = ft.TextField(
            label="New category name",
            value=selected_category.current,
            autofocus=True
        )
        
        def confirm_rename(e):
            new_name = new_name_field.value.strip()
            if not new_name:
                return
            
            success, error, count = rename_category(selected_category.current, new_name)
            
            rename_dialog.open = False
            page.update()
            
            if success:
                show_status(f"✓ Renamed category (affected {count} recipes)")
                selected_category.current = new_name
                refresh_category_list()
                if on_categories_changed:
                    on_categories_changed()
            else:
                show_status(f"Failed: {error}", True)
        
        rename_dialog = ft.AlertDialog(
            title=ft.Text("Rename Category"),
            content=new_name_field,
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: setattr(rename_dialog, 'open', False) or page.update()),
                ft.TextButton("Rename", on_click=confirm_rename)
            ]
        )
        
        page.overlay.append(rename_dialog)
        rename_dialog.open = True
        page.update()
    
    def handle_delete(e):
        """Handle category deletion"""
        if not selected_category.current:
            show_status("Please select a category to delete", True)
            return
        
        cat_to_delete = selected_category.current
        count = categories_with_counts[cat_to_delete]
        
        # Get other categories for dropdown
        other_cats = [c for c in categories_with_counts.keys() if c != cat_to_delete]
        if not other_cats:
            other_cats = ["Other"]
        
        move_to_dropdown = ft.Dropdown(
            label="Move recipes to",
            value="Other",
            options=[ft.dropdown.Option(cat) for cat in sorted(other_cats)]
        )
        
        def confirm_delete(e):
            move_to = move_to_dropdown.value
            success, error, affected = delete_category(cat_to_delete, move_to)
            
            delete_dialog.open = False
            page.update()
            
            if success:
                show_status(f"✓ Deleted category (moved {affected} recipes to '{move_to}')")
                selected_category.current = None
                refresh_category_list()
                if on_categories_changed:
                    on_categories_changed()
            else:
                show_status(f"Failed: {error}", True)
        
        delete_dialog = ft.AlertDialog(
            title=ft.Text("Delete Category?"),
            content=ft.Column([
                ft.Text(f"Delete '{cat_to_delete}' category with {count} recipes?"),
                ft.Container(height=10),
                move_to_dropdown
            ], tight=True),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: setattr(delete_dialog, 'open', False) or page.update()),
                ft.TextButton("Delete", on_click=confirm_delete)
            ]
        )
        
        page.overlay.append(delete_dialog)
        delete_dialog.open = True
        page.update()
    
    # Build the dialog
    refresh_category_list()
    
    dialog = ft.AlertDialog(
        title=ft.Text("Manage Categories"),
        content=ft.Container(
            content=ft.Column([
                ft.Text("Select a category to rename or delete:", size=14),
                ft.Container(height=10),
                ft.Container(
                    content=ft.Column(
                        [category_list],
                        scroll=ft.ScrollMode.AUTO
                    ),
                    height=300,
                    border=ft.border.all(1, ft.Colors.GREY_300),
                    border_radius=5,
                    padding=10
                ),
                ft.Container(height=10),
                status_text
            ], tight=True),
            width=400
        ),
        actions=[
            ft.TextButton(
                "Rename",
                icon=ft.Icons.EDIT,
                on_click=handle_rename
            ),
            ft.TextButton(
                "Delete",
                icon=ft.Icons.DELETE,
                icon_color=ft.Colors.RED,
                on_click=handle_delete
            ),
            ft.TextButton(
                "Close",
                on_click=lambda e: setattr(dialog, 'open', False) or page.update()
            )
        ],
        actions_alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )
    
    return dialog
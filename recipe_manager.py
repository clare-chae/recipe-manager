import sqlite3

# Connect to SQLite database (or create it)
conn = sqlite3.connect('recipes.db')
cursor = conn.cursor()

# Create tables if they don't exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    instructions TEXT
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS ingredients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS recipe_ingredients (
    recipe_id INTEGER,
    ingredient_id INTEGER,
    quantity TEXT,
    FOREIGN KEY(recipe_id) REFERENCES recipes(id),
    FOREIGN KEY(ingredient_id) REFERENCES ingredients(id)
)
''')
conn.commit()

# Functions
def add_recipe():
    name = input("Recipe name: ")
    while name == "":
        print("Recipe name cannot be empty. Please try again.")
        name = input("Recipe name: ")

    servings = input("Serves how many? (e.g. 2-4): ")

    
    print("Enter instructions line by line. Type 'done' when finished:")
    lines =[]
    while True:
        line = input("Step: ")
        if line.lower() == "done":
            break
        lines.append(line)
    instructions = "\n".join(lines)

    cursor.execute("INSERT INTO recipes (name, servings, instructions) VALUES (?, ?, ?)", (name, servings, instructions))
    recipe_id = cursor.lastrowid

    print("Enter ingredients (type 'done' when finished):")
    while True:
        ingredient_name = input("Ingredient name: ")
        if ingredient_name.lower() == "done":
            break
        quantity = input("Quantity: ")

        # Add ingredient if it doesn't exist
        cursor.execute("INSERT OR IGNORE INTO ingredients (name) VALUES (?)", (ingredient_name,))
        cursor.execute("SELECT id FROM ingredients WHERE name=?", (ingredient_name,))
        ingredient_id = cursor.fetchone()[0]

        # Link ingredient to recipe
        cursor.execute("INSERT INTO recipe_ingredients (recipe_id, ingredient_id, quantity) VALUES (?, ?, ?)",
                       (recipe_id, ingredient_id, quantity))

    conn.commit()
    print("Recipe added!\n")

def list_recipes():
    cursor.execute("SELECT id, name FROM recipes")
    recipes = cursor.fetchall()
    if recipes:
        for r in recipes:
            print(f"{r[0]}. {r[1]}")
    else:
        print("No recipes found.\n")

def view_recipe():
    keyword = input("Enter recipe name to search: ")
    
    cursor.execute("SELECT id, name, servings, instructions FROM recipes WHERE name LIKE ?", (f"%{keyword}%",))
    recipe = cursor.fetchone()
    if recipe:
        print(f"\nName: {recipe[1]}")
        print(f"\nServes: {recipe[2]}")
        print("\nIngredients:")
        cursor.execute('''
        SELECT i.name, ri.quantity
        FROM recipe_ingredients ri
        JOIN ingredients i ON ri.ingredient_id = i.id
        WHERE ri.recipe_id=?
        ''', (recipe[0],))
        for ing in cursor.fetchall():
            print(f"- {ing[0]}: {ing[1]}")
        print(f"\nInstructions:")
        print(recipe[3])
        print()
    else:
        print("Recipe not found.\n")

def search_by_ingredient():
    search = input("Enter ingredient to search: ")
    cursor.execute('''
    SELECT r.id, r.name
    FROM recipes r
    JOIN recipe_ingredients ri ON r.id = ri.recipe_id
    JOIN ingredients i ON ri.ingredient_id = i.id
    WHERE i.name LIKE ?
    ''', (f"%{search}%",))
    results = cursor.fetchall()
    if results:
        for r in results:
            print(f"{r[0]}. {r[1]}")
    else:
        print("No recipes found with that ingredient.\n")

def delete_recipe():
    keyword = input("Enter recipe name to delete: ")

    cursor.execute("SELECT id, name FROM recipes WHERE name LIKE ?", (f"%{keyword}%",))
    recipe = cursor.fetchone()

    if recipe:
        print(f"Found: {recipe[1]}")
        confirm = input("Are you sure you want to delete? (yes/no): ")
        if confirm.lower() == "yes":
            cursor.execute("DELETE FROM recipe_ingredients WHERE recipe_id = ?", (recipe[0],))
            cursor.execute("DELETE FROM recipes WHERE id = ?", (recipe[0],))
            conn.commit()
            print("Recipe deleted!")
    else:
        print("Recipe not found.")

def edit_recipe():
    keyword = input("Enter recipe name to edit: ")

    cursor.execute("SELECT id, name, instructions FROM recipes WHERE name LIKE ?", (f"%{keyword}%",))
    recipe = cursor.fetchone()

    if recipe:
        print(f"Found: {recipe[1]}")
        print(f"Current instructions: {recipe[2]}")
        print("Enter new instructions line by line. Type 'done' when finished:")
        lines =[]
        while True:
            line = input("Step: ")
            if line.lower() == "done":
                break
            lines.append(line)
        instructions = "\n".join(lines)

        # ask for new values
        # hint: what if they want to keep the current name?
        # let them just press Enter to keep it unchanged
        new_name = input(f"New name (press Enter to keep '{recipe[1]}'): ")
        

        # if they pressed Enter, keep the original value
        if new_name == "":
            new_name = recipe[1]
        

        # now write the UPDATE query and conn.commit()

        cursor.execute("UPDATE recipes SET name = ?, instructions = ? WHERE id = ?",(new_name, instructions, recipe[0]))
        conn.commit()
        print("Recipe updated!")
    
    else: 
        print("Recipe not found.")

# Main menu
def main():
    while True:
        print("Recipe Manager")
        print("1. Add Recipe")
        print("2. List Recipes")
        print("3. View Recipe")
        print("4. Search by Ingredient")
        print("5. Delete Recipe")
        print("6. Edit Recipe")
        print("7. Quit")
        choice = input("Choose an option: ")

        if choice == "1":
            add_recipe()
        elif choice == "2":
            list_recipes()
        elif choice == "3":
            view_recipe()
        elif choice == "4":
            search_by_ingredient()
        elif choice == "5":
            delete_recipe()
        elif choice == "6":
            edit_recipe()
        elif choice == "7":
            break
        else:
            print("Invalid choice. Try again.\n")

    conn.close()
    print("Goodbye!")

if __name__ == "__main__":
    main()
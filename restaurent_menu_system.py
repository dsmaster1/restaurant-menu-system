import sqlite3

conn = sqlite3.connect('menu.db')
cursor = conn.cursor()

def init_db():

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(20) UNIQUE NOT NULL,
                password TEXT NOT NULL,
                status BOOLEAN NOT NULL DEFAULT 0 )
        ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_category(
                id INTEGER PRIMARY KEY AUTOINCREMENT,   
                name TEXT UNIQUE NOT NULL)
        ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,   
                item TEXT NOT NULL,
                category_name TEXT NOT NULL,
                price DECIMAL NOT NULL,
                availability TEXT NOT NULL,
                FOREIGN KEY(category_id) REFERENCES menu_category(id),
                FOREIGN KEY(category_name) REFERENCES menu_category(name))    
        ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                category TEXT NOT NULL,      
                menu_item TEXT NOT NULL,
                item_price DECIMAL NOT NULL,   
                FOREIGN KEY(user_name) REFERENCES users(username),
                FOREIGN KEY(category) REFERENCES menu_category(name),
                FOREIGN KEY(menu_item) REFERENCES menu(item),
                FOREIGN KEY(item_price) REFERENCES menu(price))  
        ''') 
      
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payment(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                order_id INTEGER NOT NULL,
                amount DECIMAL NOT NULL,
                payment_method TEXT NOT NULL,
                payment_status TEXT DEFAULT "Completed",
                FOREIGN KEY(user_name) REFERENCES users(username),
                FOREIGN KEY(order_id) REFERENCES orders(id))
        ''')
conn.commit()


def register():
    print("---User registration---")
    try:
        username = input("Enter your username: ")
        password = input("Enter your password: ")
        cursor.execute('''
        SELECT * FROM users WHERE username = ? AND password = ?
        ''',(username,password))
        user = cursor.fetchone()
        if user:
            print("User already exists")
        else:
            cursor.execute('''
        INSERT INTO users(username, password, status) VALUES (?,?,?)
        ''',(username, password,False))
            conn.commit()
            print("User registered successfully")
    except sqlite3.IntegrityError:
        print("Username already taken!")    
       
def login():
    try:
        username = input("Enter your username: ")
        password = input("Enter your password: ")
        
        cursor.execute('''
        SELECT * FROM users WHERE username = ? AND password = ? 
        ''',(username,password))

        user = cursor.fetchone() 
        if user:
            print(f"Welcome {username}")
            if user[0] == 1:
                print("You are logged in as Admin")
                cursor.execute("UPDATE users SET status = ? WHERE id = ? ", (True,1))
                conn.commit()
                return True
            else:
                print("You are logged in as User")
                return False    
        else:
            print("Login failed: invalid credentials!")
    except Exception as e:
        print("An error occured:", e)

def add_category():
    try:
        view_categories()
        
        category = input("Add your menu category: ").lower()
        cursor.execute('''INSERT INTO menu_category(name) VALUES(?)''',(category,))
        conn.commit()
        print("\nMenu category added successfully")
    except sqlite3.IntegrityError:
        print("Category already exists")
def add_item():
    try:
        item = input("Enter your menu item name: ").lower()
        price = float(input("Enter your menu item price: "))
        availability = input("Enter menu item availabilty (yes/no): ").lower()
        
        view_categories()
        category_id = int(input("Enter your category id: "))    
        cursor.execute(''' SELECT name FROM menu_category WHERE id = ?''',(category_id,))
        name = cursor.fetchall()
        for n in name:
             
            cursor.execute('''INSERT INTO menu(category_id,item,category_name,price,availability) VALUES(?,?,?,?,?)''',(category_id,item,n[0],price,availability))
        conn.commit()
        print("Menu items added successfully")
    except ValueError:
        print("Invalid input for price or category id")
   
def edit_category():
    try:
        print("Update Category")
        category = view_categories()
        if not category:
            return
        else:
            id = int(input("Enter your category id: "))
            new_category = input("Enter your new category name: ").lower()
            cursor.execute(''' UPDATE menu_category SET name = ? WHERE id = ?''',(new_category,id))
            conn.commit()
            print("Category updated successfully")
    except ValueError:
        print("Invalid input for id")
    except sqlite3.IntegrityError:
        print("Entered category already exists")    

def edit_menu():
    try:
        print("Update Menu")
        menu = view_menu()
        if not menu:
            return

        menu_id = int(input("Enter your menu id: "))
        new_item = input("Enter your new item name: ").lower()
        new_category = input("Enter new menu category: ").lower()
        new_price = float(input("Enter new price: "))
        is_available = input("Enter availability (yes/no): ").lower()

        cursor.execute("SELECT id FROM menu_category WHERE name = ?", (new_category,))
        result = cursor.fetchone()
        if not result:
            print("Category not found.")
            return
        new_category_id = result[0]

        cursor.execute(
            '''UPDATE menu SET item = ?, category_id = ?, price = ?, availability = ? WHERE id = ?''',
            (new_item, new_category_id, new_price, is_available, menu_id)
        )
        conn.commit()
        print("Menu updated successfully")

    except ValueError:
        print("Invalid input entered")
    except Exception as e:
        print("Error:", e)

def find_item():
    try:
        print("Search Item")
        item_name = input("Enter your item name: ").lower()
        cursor.execute('''
        SELECT * FROM menu WHERE item = ?
        ''',(item_name,))
        result = cursor.fetchone()
        if result:
            print("Item found")
            print(f"Menu item: {result[2]}, Category: {result[3]}, Price: {result[4]}, Is available: {result[5]}")
        else:
            print("No item found") 
    except Exception as e:
        print("An error occured", e)
def view_categories():
    try:
        cursor.execute(''' SELECT * FROM menu_category''')
        category = cursor.fetchall()
        if category:
            print("\n---CATEGORY---")
            for cate in category:
                 print(f"Id: {cate[0]}, Name: {cate[1]}")
            return category
        else:
            print("No categories found")        
    except Exception as e:
        print("An error occured",e)        
def view_menu():
    try:
        cursor.execute(''' SELECT * FROM menu ''')
        viewMenu = cursor.fetchall()
        print("```---MENU CARD---```")
        if not viewMenu:
            print("No menu found")
            return
        print("\n---BREADS---")
        for menu in viewMenu:
            if menu[3] == "breads":
                print(f" ID: {menu[0]}, Menu item: {menu[2]}, Category: {menu[3]}, Price: {menu[4]}, Is available: {menu[5]}")

        print("\n---MAIN COURSE---")
        for menu in viewMenu:
            if menu[3] == "main course":
                print(f" ID: {menu[0]}, Menu item: {menu[2]}, Category: {menu[3]}, Price: {menu[4]}, Is available: {menu[5]}")

        print("\n---DESSERTS---")
        for menu in viewMenu:
            if menu[3] == "desserts":
                print(f" ID: {menu[0]}, Menu item: {menu[2]}, Category: {menu[3]}, Price: {menu[4]}, Is available: {menu[5]}")

        print("\n---BEVERAGES---")
        for menu in viewMenu:
            if menu[3] == "beverages":
                print(f" ID: {menu[0]}, Menu item: {menu[2]}, Category: {menu[3]}, Price: {menu[4]}, Is available: {menu[5]}")
        return viewMenu
    except Exception as e:
        print("An error occured",e)

def delete_item():
    print("Delete items")
    try:
        menu = view_menu()
        if not menu:
            return
        item_id = int(input("Enter your item id: "))
        cursor.execute(''' DELETE FROM menu WHERE id = ?''',(item_id,))
        conn.commit()
        if cursor.rowcount:
            print("Item deleted successfully")
        else:
            print("No item found") 
    except ValueError:
        print("Invalid id entered")                       
def admin_menu():
    while True:
        try:
            print("\n---Welcome to Restaurent Menu System---")
            print("\n1. Add category\n2. Add item\n3. Edit category\n4. Edit menu\n5. Find item\n6. View categories\n7. View menu\n8. Delete item\n9. Log out")
            choice = input("Enter your choice(1-9): ")
            if choice == "1":
                add_category()
            elif choice == "2":
                add_item()
            elif choice == "3":
                edit_category()
            elif choice == "4":
                edit_menu()            
            elif choice == "5":
                find_item()
            elif choice == "6":
                view_categories()
            elif choice == "7":
                view_menu()    
            elif choice == "8":
                delete_item()
            elif choice == "9":    
                print("Logged out")
                break
            else:
                print("Invalid choice")
        except ValueError:
            print("Enter an integer between 1 and 9")

def give_order():
    print("---PLACE ORDER---")
    try:
        username = input("Enter your username: ")
        menu = view_menu()
        if not menu:
            return
        item_ids = input("Enter you item ids (comma separated): ").split(',')
        order_placed = False
        for item in item_ids:
            item_id = int(item.strip())
            cursor.execute(''' SELECT * FROM menu WHERE id = ?''',(item_id,))
            result = cursor.fetchone()

            if result:
                cursor.execute(''' INSERT INTO orders(user_name,category,menu_item,item_price) VALUES(?,?,?,?)''',(username,result[3],result[2],result[4]))
                order_placed = True
            else:
                print(f"No item found with id {item_id}")
        if order_placed:
            conn.commit()
            print("Order placed successfully")
        else:
            print("No valid items selected")            
    except ValueError:
        print("Invalid input entered")            

def view_order():
    print("---YOUR ORDERS---")
    try:
        username = input("Enter your username: ")
        cursor.execute('''SELECT * FROM orders WHERE user_name = ?''',(username,))
        
        orders = cursor.fetchall()
        if orders:
        
            for order in orders:
                print(f"Category: {order[2]}, Menu item: {order[3]}, Price: {order[4]}")
        else:
            print("No orders found")
    except Exception as e:
        print("Error occured:", e)

def edit_order():
    print("\n---EDIT ORDER---")
    try:
        username = input("Enter your username: ")
        cursor.execute('SELECT * FROM orders WHERE user_name = ?', (username,))
        orders = cursor.fetchall()
        if not orders:
            print("No orders found")
            return
        print("\nYour Orders:")
        for order in orders:
            print(f"Order ID: {order[0]}, Item: {order[3]}, Category: {order[2]}, Price: {order[4]}")
       
        order_id = int(input("Enter the Order ID to edit: "))
        view_menu()
        new_item_id = int(input("Enter the new menu item ID: "))

        cursor.execute('SELECT * FROM menu WHERE id = ?', (new_item_id,))
        new_item = cursor.fetchone()

        if new_item:
            cursor.execute('''UPDATE orders  SET category = ?, menu_item = ?, item_price = ? WHERE id = ? AND user_name = ?
            ''', (new_item[3], new_item[2], new_item[4], order_id, username))
            conn.commit()
            print("Order updated successfully")
        else:
            print("Invalid item ID")
    except Exception as e:
        print("Error while editing order:", e)

def delete_order():
    print("\n---DELETE ORDER---")
    try:
        username = input("Enter your username: ")
        cursor.execute('SELECT * FROM orders WHERE user_name = ?', (username,))
        orders = cursor.fetchall()
        if orders:
            print("\nYour Orders:")
            for order in orders:
                print(f"Order ID: {order[0]}, Item: {order[3]}, Category: {order[2]}, Price: {order[4]}")

        order_id = int(input("Enter the Order ID to delete: "))

        cursor.execute('DELETE FROM orders WHERE id = ? AND user_name = ?', (order_id, username))
        conn.commit()
        if cursor.rowcount:
            print("Order deleted successfully.")
        else:
            print("No order found with that ID.")
    except Exception as e:
        print("Error while deleting order:", e)

def make_payment():
    print("\n---MAKE PAYMENT---")
    try:
        username = input("Enter your username: ")


        cursor.execute("SELECT * FROM orders WHERE user_name = ?", (username,))
        orders = cursor.fetchall()
        if not orders:
            print("No orders found")
            return
        total = 0
        print("\nYour Orders:")
        for order in orders:
            print(f"Order ID: {order[0]}, Item: {order[3]}, Price: {order[4]}")
            total += order[4]

        print(f"\nTotal Amount: {total} Rs")
        method = input("Enter payment method (cash/card/upi): ").lower()
        
        for order in orders:
            cursor.execute('''
                INSERT INTO payment(user_name, order_id, amount, payment_method)
                VALUES (?, ?, ?, ?)
            ''', (username, order[0], order[4], method))

        conn.commit()
        print("Payment completed successfully.")


    except Exception as e:
        print("Error during payment:", e)

    
def user_menu():
    print("\n---FOOD MENU---")
    while True:
        try:
            print("\n1. View Menu\n2. Place order\n3. View order\n4. Edit order\n5. Delete order\n6. Make payment\n7. Exit")
            choice = input("Enter your choice(1-4): ")
            if choice == "1":
                view_menu()
            elif choice == "2":
                give_order()
            elif choice == "3":
                view_order()
            elif choice == "4":
                edit_order()
            elif choice == "5":
                delete_order()
            elif choice == "6":
                make_payment()                     
            elif choice == "7":
                print("Thank you, Visit again")
                break  
        except ValueError:
            print("Enter and integer between 1 and 7")           
def main():
    init_db()
    
    while True:
        try:
            print(" 1. Register\n 2. Login\n 3. Exit")

            choice = int(input("Enter your choice(1-3): "))

            if choice == 1:
                    register()
            elif choice == 2:
                log = login()
                if log == True:
                    admin_menu()
                elif log == False:
                    user_menu()
                else:
                    print()                    
            elif choice == 3:
                break
            else:
                print("Invalid choice")        
        except ValueError:
            print("Enter an integer between 1 and 3")

main()
conn.close()
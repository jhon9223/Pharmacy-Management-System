import sqlite3
conn = sqlite3.connect('Pharmacy.db')
conn.execute("PRAGMA foreign_keys=ON")
c = conn.cursor()
#Table creation
c.execute("""
CREATE TABLE IF NOT EXISTS staff (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0
)
""")
c.execute("""
          CREATE TABLE IF NOT EXISTS medicine (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT NOT NULL,
          quantity REAl NOT NULL,
          price REAL NOT NULL,
          Shelf TEXT NOT NULL,
          added_by INTEGER,
          updated_by INTEGER,
          FOREIGN KEY (added_by) REFERENCES staff(id)
          FOREIGN KEY (updated_by) REFERENCES staff(id)
)
""")
conn.commit()
#STAFF CURD FUNCTIONS
def add_staff():
    while True:
        name = input("ENTER Name: ").strip()
        if not name:
            print("Name cannot be empty!")
            continue

        username = input("ENTER Username: ").strip()
        if not username:
            print("Username cannot be empty!")
            continue

        password = input("ENTER Password: ").strip()
        if not password:
            print("Password cannot be empty!")
            continue

        is_admin_input = input("Are you an Admin (Yes/No): ").strip().lower()
        is_admin = 1 if is_admin_input == "yes" else 0

        try:
            c.execute(
                "INSERT INTO staff(name, username, password, is_admin) VALUES (?, ?, ?, ?)",
                (name, username, password, is_admin)
            )
            conn.commit()
            print("STAFF Added Successfully")
            break  # exit loop after successful insert
        except sqlite3.IntegrityError:
            print("Username already exists. Please try again with a different username.")
def view_staff():
    c.execute("SELECT id,name,username,is_admin FROM staff")
    rows = c.fetchall()
    if not  rows:
        print("NO STAFF FOUND...")
    else:
        print("STAFF LIST:")
        for row in rows:
            user_type="Admin" if row[3] == 1 else "User"
            print(f"ID: {row[0]} | NAME: {row[1]} | USERNAME: {row[2]} | USER TYPE: {user_type}")
def update_staff():
    staff_id = input("ENTER STAFF ID to Update: ")
    c.execute("SELECT * FROM staff WHERE id=?",(staff_id,))
    staff = c.fetchone()
    if not staff:
        print("STAFF NOT FOUND...")
        return
    new_name= input(f"Enter New Name for id:{staff[0]},or leave blank to keep same") or staff[1] #to leave blank to the next question
    new_username= input(f"Enter new User Name for id:{staff[0]},or leave blank to keep same") or staff[2]
    new_password= input("Enter new Password or leave blank to keep same: ") or staff[3]
    new_is_admin= input(f"Change user type for id:{staff[0]},Type Yes for convert user type to admin or No to convert Admin to Staff and leave blank to keep same").lower()
    if new_is_admin == "yes":
        is_admin = 1
    elif new_is_admin == "no":
        is_admin = 0
    else:
        new_is_admin = staff[4]
    c.execute("""
          UPDATE staff
          SET name=?,username=?,password=?,is_admin=?
          WHERE id=?
          """,(new_name,new_username,new_password,new_is_admin,staff_id))
    conn.commit()
def delete_staff():
    staff_id=input("ENTER STAFF ID to Delete: ")
    c.execute("DELETE FROM staff WHERE id=?",(staff_id,))
    conn.commit()
    print("Staff Deleted Successfully")
#MEDICINE CURD
def add_medicine(added_by):
    while True:
        name = input("Enter Medicine Name: ").strip()
        if name == "":
            print("Medicine name cannot be empty!")
            continue

        qty = input("Enter Quantity: ").strip()
        if qty == "" or not qty.isdigit():
            print("Quantity must be a valid number!")
            continue
        qty = int(qty)

        price = input("Enter Price: ").strip()
        if price == "" or not price.replace('.', '', 1).isdigit():
            print("Price must be a valid number!")
            continue
        price = float(price)

        shelf = input("Enter Shelf Location: ").strip()
        if shelf == "":
            print("Shelf location cannot be empty!")
            continue

        c.execute(
            "INSERT INTO medicine (name, quantity, price, Shelf, added_by) VALUES (?, ?, ?, ?, ?)",
            (name, qty, price, shelf, added_by)
        )
        conn.commit()
        print("Medicine added successfully!")
        break
def view_medicine():
    c.execute("""
    SELECT m.id,m.name,m.quantity,m.price,m.shelf,s.name
    FROM medicine m
    LEFT JOIN staff s ON m.added_by = s.id
    """)
    rows = c.fetchall()
    if not rows:
        print("NO MEDICINE FOUND...")
    else:
        print("\n MEDICINE LIST")
        for row in rows:
            print(f"ID: {row[0]},MEDICINE Name: {row[1]},QTY: {row[2]},Price: ₹{row[3]},Shelf: {row[4]},Added by: {row[5]}")
def update_medicine(staff_id):
    med_id = input("Enter medicine ID to Update: ")
    c.execute("SELECT *FROM medicine WHERE id=?",(med_id,))
    medicine = c.fetchone()
    if not medicine:
        print("❌MEDICINE NOT FOUND!")
        return
    new_name = input(f"Enter new name for ({medicine[1]}) OR leave blank for no changes: ") or medicine[1]
    new_qty = input(f"Enter new quantity for ({medicine[2]}) OR leave blank for no changes: ") or medicine[2]
    new_price = input(f"Enter new price for ({medicine[3]}) OR leave blank for no changes: ") or medicine[3]
    new_shelf = input(f"Enter new shelf number for ({medicine[4]}) OR leave blank for no changes: ") or medicine[4]
    c.execute("""
        UPDATE medicine
        SET name=?,quantity=?,price=?,shelf=?,updated_by=?
        WHERE id=?
        """,(new_name,new_qty,new_price,new_shelf,staff_id,med_id))
    conn.commit()
    print(" Medicine Updated Successfully!")
def delete_medicine():
    med_id = input("Enter medicine ID to Delete: ")
    c.execute("DELETE FROM medicine WHERE id=?",(med_id,))
    conn.commit()
    print(" Medicine Deleted Successfully!")
def view_updated_by():
    print("Medicines and who updated them....")
    c.execute("""
        SELECT m.id,m.name,s.name
        FROM medicine m
        LEFT JOIN staff s ON m.added_by = s.id
        WHERE m.updated_by IS NOT NULL
        """)
    rows = c.fetchall()
    if rows:
        for row in rows:
            print(f"Medicine ID:{row[0]},Medicine NAME: {row[1]},Updated by: {row[2]}")
    else:
        print("No medicines have been updated yet!")
def view_added_by():
    print("Medicines and who added them....")
    c.execute("""
        SELECT m.id,m.name,s.name
        FROM medicine m
        LEFT JOIN staff s ON m.added_by = s.id
        WHERE m.added_by IS NOT NULL
        """)
    rows = c.fetchall()
    if rows:
        for row in rows:
            print(f"Medicine ID:{row[0]},Medicine NAME: {row[1]},Added by by: {row[2]}")
    else:
        print("No medicines have been added yet!")
#  Menus
def medicine_menu(staff_id):
    while True:
        print("\nMedicine Menu")
        print("1. Add Medicine")
        print("2. View Medicine")
        print("3. Update Medicine")
        print("4. Delete Medicine")
        print("5. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            add_medicine(staff_id)
        elif choice == "2":
            view_medicine()

        elif choice == "3":
            update_medicine(staff_id)
        elif choice == "4":
            delete_medicine()
        elif choice == "5":
            break
        else:
            print("Invalid choice!")
def admin_menu():
    while True:
        print("\n Admin Menu")
        print("1. View Staff")
        print("2. Update Staff")
        print("3. Delete Staff")
        print("4. View Added By")
        print("5. View Updated By")
        print("6. Logout")

        choice = input("Enter choice: ")

        if choice == "1":
            view_staff()
        elif choice == "2":
            update_staff()
        elif choice == "3":
            delete_staff()
        elif choice == "4":
            view_added_by()
        elif choice == "5":
            view_updated_by()
        elif choice == "6":
            break
        else:
            print("Invalid choice!")
#LOGIN FUNCTIONS
def staff_login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    c.execute("SELECT * FROM staff WHERE username = ? AND password = ?",(username,password))
    staff = c.fetchone()
    if staff:
        print(f"Welcome {staff[1]}")
        medicine_menu(staff[0])
    else:
        print("Incorrect Username or Password!")
def admin_login():
    username = input("Enter username: ")
    password = input("Enter password: ")
    c.execute("SELECT * FROM staff WHERE username =? AND password =? AND is_admin = 1",(username,password))
    admin = c.fetchone()
    if admin:
        print(f"Welcome {admin[1]}")
        admin_menu()
    else:
        print("Access Denied not an admin/ incorrect password or username !")
def main():
    while True:
        print("\n Pharmacy Management System ")
        print("1. Staff Login (Access Medicine Menu)")
        print("2. Staff Management (Add Staff)")
        print("3. Admin Login (For Delete,Update,view staff details,and also to view which staff added and updated the Medicine)")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            staff_login()
        elif choice == "2":
            add_staff()
        elif choice == "3":
            admin_login()
        elif choice == "4":
            print("Exiting program...")
            conn.close()
            break
        else:
            print("Invalid choice!")
if __name__ == "__main__":
    main()












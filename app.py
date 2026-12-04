import re
import sqlite3
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '\-.&]*$")
PRICE_PATTERN = re.compile(r"^\d+(\.\d{1,2})?$")

def is_valid_name(value):
  return bool(NAME_PATTERN.match(value))

def is_valid_price(value):
  return bool(PRICE_PATTERN.match(value))

def ask_valid(prompt, validator, error_message):
  while True:
    value=input(prompt).strip()
    if validator(value):
      return value
    print(error_message)

class MakeupWorld:
  def __init__(self,filename="record.txt",db_name="makeup.db"):
    self.filename=filename
    self.db_name=db_name
    self.conn=sqlite3.connect(self.db_name)
    self.conn.execute("""CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL,
      price REAL NOT NULL,
      company TEXT NOT NULL,
      use TEXT NOT NULL)""")
    self.conn.commit()
  def create_backup(self):
    import shutil
    backup_file = self.filename.replace(".txt"," backup.txt")
    shutil.copy(self.filename,backup_file)
    print(f"Backup created as:{backup_file}")

  def add_product(self):
    print("Welcome to MakeupStore")
    name_error="Invalid input!Use letters, numbers, spaces, apostrophes, hyphens, periods or &"
    product=ask_valid("Enter product name: ",is_valid_name,name_error)
    price=ask_valid("Enter product price: ",is_valid_price,"Invalid input!Price should be a number like 1200 or 9.99")
    company=ask_valid("Enter product company: ",is_valid_name,name_error)
    use=ask_valid("Enter use of product: ",is_valid_name,name_error)

    try:
      self.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        (product, float(price), company, use))
      self.conn.commit()
      print("Product added")
    except sqlite3.Error as e:
      print(f"Error saving:{e}")
  def search_product(self,field):
    column = "name" if field == "Product" else "company"
    value=input(f"Enter the {field.lower()} to search product: ").strip()
    rows=self.conn.execute(
      f"SELECT name, price, company, use FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    for name,price,company,use in rows:
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print("---------------------------")
  def delete_product(self,field):
    column = "name" if field == "Product" else "company"
    value=input(f"Enter the {field.lower()} to delete product: ").strip()
    rows=self.conn.execute(
      f"SELECT id, name, price, company, use FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    deleted=False
    for pid,name,price,company,use in rows:
      print("\n Matched Product Record:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print("---------------------------")
      confirm=input("Do you want to delete this(yes/no): ").strip().lower()
      if confirm == "yes":
        self.conn.execute("DELETE FROM products WHERE id = ?", (pid,))
        self.conn.commit()
        deleted=True
    if deleted:
      print("Selected product deleted")
    else:
      print("No products were deleted")
  def edit_product(self,field):
    column = "name" if field == "Product" else "company"
    value=input(f"Enter the {field.lower()} to edit product: ").strip()
    rows=self.conn.execute(
      f"SELECT id, name, price, company, use FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    updated=False
    for pid,name,price,company,use in rows:
      print("\n Matched Product Record:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print("---------------------------")
      confirm=input("Are you sure you want to edit this product(yes/no): ").strip().lower()
      if confirm == "yes":
        while True:
          new_name=input("Enter product name: ").strip()
          if new_name.replace(" ","").isalpha():
            break
          else:
            print("Invalid input!Product should only contains alphabets")
        while True:
          new_price=input("Enter product price: ").strip()
          if new_price.isdigit():
            break
          else:
            print("Invalid input!Price should only contains numbers")
        while True:
          new_company=input("Enter product company: ").strip()
          if new_company.replace(" ","").isalpha():
            break
          else:
            print("Invalid input!Company should only contain alphabets")
        while True:
          new_use=input("Enter use of product: ").strip()
          if new_use.replace(" ","").isalpha():
            break
          else:
            print("Invalid input!Use should only contains alphabets")
        self.conn.execute(
          "UPDATE products SET name=?, price=?, company=?, use=? WHERE id=?",
          (new_name, float(new_price), new_company, new_use, pid))
        self.conn.commit()
        updated=True
    if updated:
      print("Selected product updated successfully.")
    else:
      print("No products were updated")
  def list_product_names(self):
    rows=self.conn.execute("SELECT name FROM products ORDER BY id").fetchall()
    if rows:
      print("All Product Names")
      for idx,(name,) in enumerate(rows,1):
        print(f"{idx}.{name}")
    else:
      print("No product found")
  def print_all_products(self):
    rows=self.conn.execute(
      "SELECT name, price, company, use FROM products ORDER BY id").fetchall()
    if not rows:
      print("No products found")
      return
    for num,(name,price,company,use) in enumerate(rows,1):
      print(f"\nProduct {num}:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
  def import_from_text(self,filename):
    try:
      with open(filename,"r",encoding="UTF-8") as f:
        lines=f.read().splitlines()
    except FileNotFoundError:
      print("No file found")
      return 0
    records=[]
    record={}
    for line in lines:
      line=line.strip()
      if line=="---------------------------":
        if len(record)==4:
          records.append(record)
        record={}
      elif ":" in line:
        key,value=line.split(":",1)
        record[key.strip()]=value.strip()
    if len(record)==4:
      records.append(record)
    for r in records:
      self.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        (r["Product"], float(r["Price"]), r["Company"], r["Use"]))
    self.conn.commit()
    print(f"Imported {len(records)} products")
    return len(records)
if __name__ == "__main__":
  obj=MakeupWorld()
  while True:
    print("\n1.Add product")
    print("2.Search product")
    print("3.Delete Product")
    print("4.Edit product")
    print("5.List all product names")
    print("6.List all products")
    print("7.Exit")
    choice=input("Enter your choice(1-7): ")
    if choice == '1':
      obj.add_product()
    elif choice == '2':
      field=input("Search by (Product/Company): ").strip().capitalize()
      if field in ["Product","Company"]:
        obj.search_product(field)
      else:
        print("Invalid input!Please enter Product or Company")
    elif choice == "3":
      field=input("Delete by (Product/Company): ").strip().capitalize()
      if field in ["Product" , "Company"]:
        obj.delete_product(field)
      else:
        print("Invalid input!Please enter Product or Company")
    elif choice == "4":
      field=input("Edit by (Product/Company): ").strip().capitalize()
      if field in ["Product" ,"Company"]:
        obj.edit_product(field)
      else:
        print("Invalid input!Please enter Product or Company")
    elif choice == "5":
      obj.list_product_names()
    elif choice == "6":
      obj.print_all_products()
    elif choice == "7":
      print("Exiting Makeup world. Goodbye!")
      break
    else:
      print("Invalid input!Try again")

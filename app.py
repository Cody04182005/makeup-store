import csv
import re
import sqlite3
NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 '\-.&]*$")
PRICE_PATTERN = re.compile(r"^\d+(\.\d{1,2})?$")
NAME_ERROR = "Invalid input!Use letters, numbers, spaces, apostrophes, hyphens, periods or &"
PRICE_ERROR = "Invalid input!Price should be a number like 1200 or 9.99"
QUANTITY_PATTERN = re.compile(r"^\d+$")
QUANTITY_ERROR = "Invalid input!Quantity should be a whole number like 0 or 25"

def is_valid_name(value):
  return bool(NAME_PATTERN.match(value))

def is_valid_price(value):
  return bool(PRICE_PATTERN.match(value))

def is_valid_quantity(value):
  return bool(QUANTITY_PATTERN.match(value))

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
      use TEXT NOT NULL,
      quantity INTEGER NOT NULL DEFAULT 0)""")
    columns=[row[1] for row in self.conn.execute("PRAGMA table_info(products)")]
    if "quantity" not in columns:
      self.conn.execute("ALTER TABLE products ADD COLUMN quantity INTEGER NOT NULL DEFAULT 0")
    self.conn.commit()
  def create_backup(self):
    import shutil
    backup_file = self.filename.replace(".txt"," backup.txt")
    shutil.copy(self.filename,backup_file)
    print(f"Backup created as:{backup_file}")

  def add_product(self):
    print("Welcome to MakeupStore")
    product=ask_valid("Enter product name: ",is_valid_name,NAME_ERROR)
    price=ask_valid("Enter product price: ",is_valid_price,PRICE_ERROR)
    company=ask_valid("Enter product company: ",is_valid_name,NAME_ERROR)
    use=ask_valid("Enter use of product: ",is_valid_name,NAME_ERROR)
    quantity=ask_valid("Enter stock quantity: ",is_valid_quantity,QUANTITY_ERROR)

    try:
      self.conn.execute(
        "INSERT INTO products (name, price, company, use, quantity) VALUES (?, ?, ?, ?, ?)",
        (product, float(price), company, use, int(quantity)))
      self.conn.commit()
      print("Product added")
    except sqlite3.Error as e:
      print(f"Error saving:{e}")
  def search_product(self,field):
    column = "name" if field == "Product" else "company"
    value=input(f"Enter the {field.lower()} to search product: ").strip()
    rows=self.conn.execute(
      f"SELECT name, price, company, use, quantity FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    for name,price,company,use,quantity in rows:
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print(f"Quantity:{quantity}")
      print("---------------------------")
  def delete_product(self,field):
    column = "name" if field == "Product" else "company"
    value=input(f"Enter the {field.lower()} to delete product: ").strip()
    rows=self.conn.execute(
      f"SELECT id, name, price, company, use, quantity FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    deleted=False
    for pid,name,price,company,use,quantity in rows:
      print("\n Matched Product Record:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print(f"Quantity:{quantity}")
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
      f"SELECT id, name, price, company, use, quantity FROM products WHERE {column} = ? COLLATE NOCASE",
      (value,)).fetchall()
    if not rows:
      print(f"No product found with that {field.lower()} name")
      return
    updated=False
    for pid,name,price,company,use,quantity in rows:
      print("\n Matched Product Record:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print(f"Quantity:{quantity}")
      print("---------------------------")
      confirm=input("Are you sure you want to edit this product(yes/no): ").strip().lower()
      if confirm == "yes":
        new_name=ask_valid("Enter product name: ",is_valid_name,NAME_ERROR)
        new_price=ask_valid("Enter product price: ",is_valid_price,PRICE_ERROR)
        new_company=ask_valid("Enter product company: ",is_valid_name,NAME_ERROR)
        new_use=ask_valid("Enter use of product: ",is_valid_name,NAME_ERROR)
        new_quantity=ask_valid("Enter stock quantity: ",is_valid_quantity,QUANTITY_ERROR)
        self.conn.execute(
          "UPDATE products SET name=?, price=?, company=?, use=?, quantity=? WHERE id=?",
          (new_name, float(new_price), new_company, new_use, int(new_quantity), pid))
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
      "SELECT name, price, company, use, quantity FROM products ORDER BY id").fetchall()
    if not rows:
      print("No products found")
      return
    self.print_rows(rows)
  def print_rows(self,rows):
    for num,(name,price,company,use,quantity) in enumerate(rows,1):
      print(f"\nProduct {num}:")
      print(f"Product:{name}")
      print(f"Price:{price}")
      print(f"Company:{company}")
      print(f"Use:{use}")
      print(f"Quantity:{quantity}")
  def list_products_sorted(self,sort_by="name",descending=False):
    columns={"name":"name COLLATE NOCASE","price":"price","quantity":"quantity"}
    if sort_by not in columns:
      print("Invalid sort option!Choose name, price or quantity")
      return
    direction="DESC" if descending else "ASC"
    rows=self.conn.execute(
      f"SELECT name, price, company, use, quantity FROM products ORDER BY {columns[sort_by]} {direction}, id").fetchall()
    if not rows:
      print("No products found")
      return
    print(f"Products sorted by {sort_by} ({'descending' if descending else 'ascending'})")
    self.print_rows(rows)
  def export_to_csv(self,filename="products.csv"):
    rows=self.conn.execute(
      "SELECT name, price, company, use, quantity FROM products ORDER BY id").fetchall()
    try:
      with open(filename,"w",newline="",encoding="UTF-8") as f:
        writer=csv.writer(f)
        writer.writerow(["Product","Price","Company","Use","Quantity"])
        writer.writerows(rows)
    except OSError as e:
      print(f"Error exporting:{e}")
      return 0
    print(f"Exported {len(rows)} products to {filename}")
    return len(rows)
  def import_from_text(self,filename):
    try:
      with open(filename,"r",encoding="UTF-8") as f:
        lines=f.read().splitlines()
    except FileNotFoundError:
      print("No file found")
      return 0
    required=("Product","Price","Company","Use")
    records=[]
    record={}
    for line in lines:
      line=line.strip()
      if line=="---------------------------":
        if all(k in record for k in required):
          records.append(record)
        record={}
      elif ":" in line:
        key,value=line.split(":",1)
        record[key.strip()]=value.strip()
    if all(k in record for k in required):
      records.append(record)
    for r in records:
      self.conn.execute(
        "INSERT INTO products (name, price, company, use, quantity) VALUES (?, ?, ?, ?, ?)",
        (r["Product"], float(r["Price"]), r["Company"], r["Use"], int(r.get("Quantity",0))))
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
    print("8.List products sorted")
    print("9.Export products to CSV")
    print("10.Import from text file")
    choice=input("Enter your choice(1-10): ")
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
    elif choice == "8":
      sort_by=input("Sort by (name/price/quantity): ").strip().lower()
      order=input("Order (asc/desc): ").strip().lower()
      obj.list_products_sorted(sort_by, order == "desc")
    elif choice == "9":
      filename=input("CSV file name (press Enter for products.csv): ").strip() or "products.csv"
      obj.export_to_csv(filename)
    elif choice == "10":
      filename=input("Enter text file to import: ").strip()
      obj.import_from_text(filename)
    else:
      print("Invalid input!Try again")

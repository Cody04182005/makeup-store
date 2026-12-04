import csv
import pytest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import MakeupWorld


# Fixture to create a temp file and object
@pytest.fixture
def makeup_obj(tmp_path):
    test_file = tmp_path / "record.txt"
    return MakeupWorld(filename=str(test_file), db_name=str(tmp_path / "test.db"))

def test_add_product(makeup_obj, monkeypatch):
    inputs = iter(["Lipstick", "1200", "Maybelline", "Makeup", "10"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.add_product()

    row = makeup_obj.conn.execute(
        "SELECT name, price, company, use, quantity FROM products").fetchone()
    assert row == ("Lipstick", 1200.0, "Maybelline", "Makeup", 10)

def test_search_product(makeup_obj, monkeypatch, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Lipstick", 1200, "Maybelline", "Makeup"))
    makeup_obj.conn.commit()

    monkeypatch.setattr("builtins.input", lambda _: "lipstick")
    makeup_obj.search_product("Product")
    captured = capsys.readouterr()

    assert "Lipstick" in captured.out
    assert "Maybelline" in captured.out

def test_delete_product(makeup_obj, monkeypatch, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Lipstick", 1200, "Maybelline", "Makeup"))
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Foundation", 2500, "Loreal", "Makeup"))
    makeup_obj.conn.commit()

    inputs = iter(["Lipstick", "yes"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.delete_product("Product")
    captured = capsys.readouterr()

    assert "Selected product deleted" in captured.out
    names = [r[0] for r in makeup_obj.conn.execute("SELECT name FROM products")]
    assert names == ["Foundation"]

def test_edit_product(makeup_obj, monkeypatch, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Foundation", 2500, "Loreal", "Makeup"))
    makeup_obj.conn.commit()

    inputs = iter([
        "Foundation",   # search value
        "yes",          # confirm edit
        "Powder",       # new product name
        "1800",         # new price
        "Maybelline",   # new company
        "Makeup",       # new use
        "25"            # new quantity
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.edit_product("Product")
    captured = capsys.readouterr()

    assert "Selected product updated successfully" in captured.out
    rows = makeup_obj.conn.execute(
        "SELECT name, price, company, use, quantity FROM products").fetchall()
    assert rows == [("Powder", 1800.0, "Maybelline", "Makeup", 25)]

def test_list_product_names(makeup_obj, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Lipstick", 1200, "Maybelline", "Makeup"))
    makeup_obj.conn.commit()

    makeup_obj.list_product_names()
    captured = capsys.readouterr()

    assert "1.Lipstick" in captured.out

def test_print_all_products(makeup_obj, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Lipstick", 1200, "Maybelline", "Makeup"))
    makeup_obj.conn.commit()

    makeup_obj.print_all_products()
    captured = capsys.readouterr()

    assert "Lipstick" in captured.out
    assert "Maybelline" in captured.out
def test_import_from_text(makeup_obj, tmp_path):
    old_file = tmp_path / "old.txt"
    old_file.write_text(
        "Product:Lipstick\nPrice:1200\nCompany:Maybelline\nUse:Makeup\n"
        "---------------------------\n"
        "Product:Foundation\nPrice:2500\nCompany:L'Oreal\nUse:Makeup\n",
        encoding="UTF-8")

    count = makeup_obj.import_from_text(str(old_file))

    assert count == 2
    names = [r[0] for r in makeup_obj.conn.execute(
        "SELECT name FROM products ORDER BY id")]
    assert names == ["Lipstick", "Foundation"]
    quantities = [r[0] for r in makeup_obj.conn.execute(
        "SELECT quantity FROM products ORDER BY id")]
    assert quantities == [0, 0]


def test_add_product_decimal_price_and_apostrophe(makeup_obj, monkeypatch):
    inputs = iter(["Lip Gloss 2", "9.99", "L'Oreal", "Shine", "5"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.add_product()

    row = makeup_obj.conn.execute(
        "SELECT name, price, company, use FROM products").fetchone()
    assert row == ("Lip Gloss 2", 9.99, "L'Oreal", "Shine")


def test_add_product_retries_bad_price(makeup_obj, monkeypatch, capsys):
    inputs = iter(["Gloss", "abc", "9.99", "Maybelline", "Shine", "5"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.add_product()

    assert "Invalid input" in capsys.readouterr().out
    row = makeup_obj.conn.execute("SELECT price FROM products").fetchone()
    assert row == (9.99,)


def test_edit_product_decimal_price_and_capital_yes(makeup_obj, monkeypatch):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Foundation", 2500, "Loreal", "Makeup"))
    makeup_obj.conn.commit()

    inputs = iter(["Foundation", "Yes", "L'Oreal Paris", "19.99", "L'Oreal", "Glow", "7"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.edit_product("Product")

    row = makeup_obj.conn.execute(
        "SELECT name, price, company, use FROM products").fetchone()
    assert row == ("L'Oreal Paris", 19.99, "L'Oreal", "Glow")


def test_edit_product_retries_bad_price(makeup_obj, monkeypatch, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use) VALUES (?, ?, ?, ?)",
        ("Foundation", 2500, "Loreal", "Makeup"))
    makeup_obj.conn.commit()

    inputs = iter(["Foundation", "yes", "Powder", "abc", "1800", "Maybelline", "Makeup", "7"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.edit_product("Product")

    assert "Invalid input" in capsys.readouterr().out
    row = makeup_obj.conn.execute("SELECT price FROM products").fetchone()
    assert row == (1800.0,)


def test_add_product_stores_quantity_and_retries_bad_quantity(makeup_obj, monkeypatch, capsys):
    inputs = iter(["Gloss", "9.99", "Maybelline", "Shine", "-3", "abc", "12"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.add_product()

    assert "Quantity should be a whole number" in capsys.readouterr().out
    row = makeup_obj.conn.execute("SELECT quantity FROM products").fetchone()
    assert row == (12,)


def test_search_shows_quantity(makeup_obj, monkeypatch, capsys):
    makeup_obj.conn.execute(
        "INSERT INTO products (name, price, company, use, quantity) VALUES (?, ?, ?, ?, ?)",
        ("Lipstick", 1200, "Maybelline", "Makeup", 7))
    makeup_obj.conn.commit()
    monkeypatch.setattr("builtins.input", lambda _: "Lipstick")

    makeup_obj.search_product("Product")

    assert "Quantity:7" in capsys.readouterr().out


def test_import_reads_optional_quantity(makeup_obj, tmp_path):
    old_file = tmp_path / "stock.txt"
    old_file.write_text(
        "Product:Lipstick\nPrice:1200\nCompany:Maybelline\nUse:Makeup\nQuantity:5\n",
        encoding="UTF-8")

    makeup_obj.import_from_text(str(old_file))

    row = makeup_obj.conn.execute("SELECT quantity FROM products").fetchone()
    assert row == (5,)


def test_existing_database_gets_quantity_column(tmp_path):
    import sqlite3
    from app import MakeupWorld
    db_path = str(tmp_path / "old.db")
    old = sqlite3.connect(db_path)
    old.execute("""CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, price REAL NOT NULL,
        company TEXT NOT NULL, use TEXT NOT NULL)""")
    old.execute("INSERT INTO products (name, price, company, use) VALUES ('Lipstick', 1200, 'Maybelline', 'Makeup')")
    old.commit()
    old.close()

    world = MakeupWorld(filename=str(tmp_path / "record.txt"), db_name=db_path)

    row = world.conn.execute("SELECT name, quantity FROM products").fetchone()
    assert row == ("Lipstick", 0)


def add_row(world, name, price, quantity):
    world.conn.execute(
        "INSERT INTO products (name, price, company, use, quantity) VALUES (?, ?, ?, ?, ?)",
        (name, price, "Brand", "Use", quantity))
    world.conn.commit()


def test_list_products_sorted_by_price(makeup_obj, capsys):
    add_row(makeup_obj, "Blush", 30, 1)
    add_row(makeup_obj, "Gloss", 10, 2)
    add_row(makeup_obj, "Powder", 20, 3)

    makeup_obj.list_products_sorted("price")
    out = capsys.readouterr().out

    assert out.index("Gloss") < out.index("Powder") < out.index("Blush")


def test_list_products_sorted_by_name_ignores_case(makeup_obj, capsys):
    add_row(makeup_obj, "powder", 20, 1)
    add_row(makeup_obj, "Blush", 30, 1)
    add_row(makeup_obj, "Gloss", 10, 1)

    makeup_obj.list_products_sorted("name")
    out = capsys.readouterr().out

    assert out.index("Blush") < out.index("Gloss") < out.index("powder")


def test_list_products_sorted_descending_by_quantity(makeup_obj, capsys):
    add_row(makeup_obj, "Blush", 30, 5)
    add_row(makeup_obj, "Gloss", 10, 50)
    add_row(makeup_obj, "Powder", 20, 15)

    makeup_obj.list_products_sorted("quantity", descending=True)
    out = capsys.readouterr().out

    assert out.index("Gloss") < out.index("Powder") < out.index("Blush")


def test_list_products_sorted_rejects_unknown_option(makeup_obj, capsys):
    add_row(makeup_obj, "Blush", 30, 5)

    makeup_obj.list_products_sorted("color")

    assert "Invalid sort option" in capsys.readouterr().out


def test_list_products_sorted_empty(makeup_obj, capsys):
    makeup_obj.list_products_sorted("name")

    assert "No products found" in capsys.readouterr().out


def test_export_to_csv_writes_header_and_rows(makeup_obj, tmp_path, capsys):
    add_row(makeup_obj, "L'Oreal Gloss", 9.99, 12)
    add_row(makeup_obj, "Blush", 30, 0)
    out_file = tmp_path / "out.csv"

    count = makeup_obj.export_to_csv(str(out_file))

    assert count == 2
    assert "Exported 2 products" in capsys.readouterr().out
    with open(out_file, newline="", encoding="UTF-8") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["Product", "Price", "Company", "Use", "Quantity"]
    assert rows[1] == ["L'Oreal Gloss", "9.99", "Brand", "Use", "12"]
    assert rows[2] == ["Blush", "30.0", "Brand", "Use", "0"]


def test_export_to_csv_empty_database_writes_header_only(makeup_obj, tmp_path):
    out_file = tmp_path / "empty.csv"

    count = makeup_obj.export_to_csv(str(out_file))

    assert count == 0
    with open(out_file, newline="", encoding="UTF-8") as f:
        rows = list(csv.reader(f))
    assert rows == [["Product", "Price", "Company", "Use", "Quantity"]]


def test_export_to_csv_reports_unwritable_path(makeup_obj, tmp_path, capsys):
    bad_path = tmp_path / "missing_folder" / "out.csv"

    count = makeup_obj.export_to_csv(str(bad_path))

    assert count == 0
    assert "Error exporting" in capsys.readouterr().out

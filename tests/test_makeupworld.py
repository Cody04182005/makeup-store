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
    inputs = iter(["Lipstick", "1200", "Maybelline", "Makeup"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    makeup_obj.add_product()

    row = makeup_obj.conn.execute(
        "SELECT name, price, company, use FROM products").fetchone()
    assert row == ("Lipstick", 1200.0, "Maybelline", "Makeup")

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
    # Arrange: write original record
    with open(makeup_obj.filename, "w", encoding="UTF-8") as f:
        f.write("Product:Foundation\nPrice:2500\nCompany:Loreal\nUse:Makeup\n---------------------------\n")

    # Mock inputs: search value + confirmation + new details
    inputs = iter([
        "Foundation",   # search value
        "yes",          # confirm edit
        "Powder",       # new Product
        "1800",         # new Price
        "Maybelline",   # new Company
        "Makeup"        # new Use
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    # Act
    makeup_obj.edit_product("Product")
    captured = capsys.readouterr()

    # Assert
    assert "Selected product updated successfully" in captured.out

    # File should contain updated product
    with open(makeup_obj.filename, "r", encoding="UTF-8") as f:
        content = f.read()
    assert "Powder" in content
    assert "1800" in content
    assert "Maybelline" in content
    assert "Foundation" not in content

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
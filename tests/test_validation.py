import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import is_valid_name, is_valid_price, is_valid_quantity, ask_valid


def test_valid_names():
    assert is_valid_name("Lipstick")
    assert is_valid_name("L'Oreal")
    assert is_valid_name("Lip Gloss 2")
    assert is_valid_name("Rose-Gold")


def test_invalid_names():
    assert not is_valid_name("")
    assert not is_valid_name("!!!")
    assert not is_valid_name("<script>")


def test_valid_prices():
    assert is_valid_price("1200")
    assert is_valid_price("9.99")
    assert is_valid_price("0.5")


def test_invalid_prices():
    assert not is_valid_price("abc")
    assert not is_valid_price("-5")
    assert not is_valid_price("1.234")
    assert not is_valid_price("")


def test_ask_valid_retries(monkeypatch, capsys):
    inputs = iter(["abc", "9.99"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    result = ask_valid("Price: ", is_valid_price, "Invalid price")

    assert result == "9.99"
    assert "Invalid price" in capsys.readouterr().out


def test_valid_quantities():
    assert is_valid_quantity("0")
    assert is_valid_quantity("25")


def test_invalid_quantities():
    assert not is_valid_quantity("")
    assert not is_valid_quantity("-1")
    assert not is_valid_quantity("2.5")
    assert not is_valid_quantity("abc")

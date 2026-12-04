# Makeup Store Management (Improved Fork)

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-30%20Passed-success.svg)]()

![Banner](banner.png)

## Original project

This repository is a fork of [Rumaisas-islam/makeup-store](https://github.com/Rumaisas-islam/makeup-store). I forked it for a class project (BAN 701) in which I improve an existing public Python repository, using branches and pull requests, and document the process.

### What the original did

The original is a menu-driven Python command-line app for managing a cosmetics shop. It could add, search, edit and delete products, list product names, and list full product details. Products were stored in a plain text file (`record.txt`) as four `Field:value` lines followed by a dashed separator line. Search, edit and delete read the whole file and matched records with regular expressions. The original had four pytest tests.

## Summary of my improvements

Each improvement was developed on its own feature branch and merged through a pull request.

### 1. SQLite storage (`feature/sqlite-storage`)

- Replaced the text file with a SQLite database (`makeup.db`, using Python's built-in `sqlite3`).
- Converted add, search, edit, delete, list names and list all products to SQL queries.
- Fixed a data-loss bug: in the text-file version, deleting a product could erase a final record that had no trailing separator line.
- Added `import_from_text` to load records from an old `record.txt`-style file (including a final record without a separator).
- Updated the existing tests to use a temporary database and added tests for the import.

### 2. Shared input validation (`refactor/validation`)

- Replaced the four repeated input loops in `add_product` and `edit_product` with one reusable function, `ask_valid`, plus the validators `is_valid_name` and `is_valid_price`.
- Prices can now be decimals such as `9.99` (the original accepted only whole numbers).
- Names can now include digits, apostrophes, hyphens, periods and `&`, such as `L'Oreal` or `Lip Gloss 2` (the original accepted only letters and spaces, which rejected the `L'Oreal` entry in its own `sample.txt`).
- Confirmations accept `Yes` as well as `yes`.
- Added `tests/test_validation.py` and new add/edit tests.

### 3. Stock quantity, sorting and CSV export (`feature/stock-sort-export`)

- **Stock quantity:** a new `quantity` column. An existing `makeup.db` is upgraded automatically (existing products get 0). Add and edit ask for a whole-number quantity, and quantity appears in search, edit, delete and listings.
- **Sorted listing:** `list_products_sorted` lists products by name (ignoring case), price or quantity, ascending or descending (menu option 8).
- **CSV export:** `export_to_csv` writes all products to a CSV file with a header row (menu option 9). It reports an error instead of crashing if the file cannot be written.
- **Menu:** the old-data importer is available as menu option 10.
- Added `requirements.txt` and added `products.csv` to `.gitignore`.

### Changes from my Part 1 proposal

My final implementation matches the three improvements in my proposal. I did not substantially change, replace or remove any of them. One small addition: I made the old-data importer reachable from the menu.

## Features

| Menu option | Description |
| --- | --- |
| 1. Add product | Add a product with name, price, company, use and stock quantity |
| 2. Search product | Find products by name or company (not case sensitive) |
| 3. Delete product | Delete matching products, with confirmation |
| 4. Edit product | Update a matching product, with confirmation |
| 5. List all product names | Numbered list of names |
| 6. List all products | Full details for every product |
| 7. Exit | Quit the program |
| 8. List products sorted | Sort by name, price or quantity, ascending or descending |
| 9. Export products to CSV | Write all products to a CSV file |
| 10. Import from text file | Load products from an old text-format file such as `sample.txt` |

## Project structure

```
makeup-store/
|-- app.py                   # Main program
|-- requirements.txt         # Dependencies (pytest)
|-- sample.txt               # Example product data in the old text format
|-- banner.png               # Project banner
|-- LICENSE                  # MIT license
|-- README.md                # Project documentation
|-- tests/
|   |-- test_makeupworld.py  # Tests for the app
|   `-- test_validation.py   # Tests for the validation helpers
`-- .gitignore               # Ignores the database, CSV exports and caches
```

## Installation and run instructions

Requires Python 3 (I tested with Python 3.12 on Windows). The app itself uses only the standard library. pytest is needed only to run the tests.

1. Clone this repository:

   ```bash
   git clone https://github.com/Cody04182005/makeup-store.git
   cd makeup-store
   ```

2. Install the test dependency:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the program:

   ```bash
   python app.py
   ```

   The database file `makeup.db` is created in the project folder the first time you run it.

4. To try it with sample data, choose option `10` and enter `sample.txt`, then choose `6` to list the products.

## Testing

Run all tests with:

```bash
pytest
```

All 30 tests pass. Testing performed:

- Add, search, edit, delete, list names and list all products against a temporary database.
- Regression test for the original data-loss bug (deleting one product must not affect others).
- Importing old text data, including a final record with no separator and an optional `Quantity:` line.
- Validation of names, prices and quantities, including retry behavior on bad input.
- Decimal prices, names with apostrophes, and `Yes` vs `yes` confirmations.
- Upgrading an old database that has no `quantity` column.
- Sorting by price, name (ignoring case) and quantity in both directions, an unknown sort option, and an empty database.
- CSV export with rows, with an empty database, and with an unwritable path.

### Known limitations

- The interactive menu loop at the bottom of `app.py` is tested by hand only, not by automated tests.
- Importing the same text file twice adds duplicate products. There is no duplicate detection.
- Deleting a product is permanent. The original's text-file backup was removed along with the text-file storage, and the unused `create_backup` method is still in the code.
- Names are matched exactly (ignoring case), not partially, and prices allow at most two decimal places.
- A single-user command-line app with no login or concurrent access handling.
- Text-file import expects the original `Field:value` format and will stop with an error if a `Price` or `Quantity` value is not a number.

## Use of generative AI

I used Claude (an AI assistant from Anthropic) throughout this project, and I want to be clear about how.

- **Choosing the repository:** Claude helped me compare repositories from the assignment list, read this repo's code, and identify real bugs and weaknesses (the data-loss bug, the strict validation, and the duplicated code), which became my proposal.
- **Code:** Claude proposed the design for each improvement and wrote some of the code and tests.
- **Git and GitHub:** Claude helped me with the Git commands and the pull-request steps.

I ran `pytest` and committed each step myself, and I debugged problems along the way, including indentation mistakes and files not being saved, before the tests passed.

### Reflection

Using AI made this project faster and helped me find bugs I might have missed, but it also showed me where I need to stay in control. Several times the code did not work until I checked the details myself: a file I had not saved, mismatched indentation, and VS Code overwriting files that were edited outside the editor. Reading the diffs and running the tests before each commit mattered, because a change that looks right can still fail. I learned the Git workflow (branches, pull requests and merges), how SQLite replaces a fragile text format, and why shared validation functions and tests make code easier to change. My main lesson is that AI is most useful when I understand the code well enough to review it, test it and explain it.

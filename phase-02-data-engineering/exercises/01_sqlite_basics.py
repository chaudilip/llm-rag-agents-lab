"""
Exercise 1: SQL (Structured Query Language) basics with sqlite3
==================================================================

What this teaches:
    The four moves you'll use constantly in data engineering work: CREATE
    TABLE, INSERT, SELECT, and JOIN + GROUP BY -- all from Python's
    standard-library `sqlite3` module, no server, no install. You'll build
    two tables (`products`, `orders`), load rows into them, and write a
    JOIN query that computes revenue per product. Every query here uses
    parameterized placeholders (`?`) instead of building SQL strings with
    f-strings/`.format()` -- this is the SAME lesson as "never build a
    MongoDB/SQL query by concatenating user input into a string" from
    backend web development: string-building a query lets an attacker
    smuggle in SQL they control (a "SQL injection" attack, e.g. sending a
    name like `x'; DROP TABLE products; --`); parameters keep data and code
    separate so that's structurally impossible.

    Think of a DataFrame (Exercise 4, Phase 1) as one in-memory table --
    SQL is what you reach for once you have MULTIPLE related tables that
    need joining, or when the data is too big to load into memory at once.

How to run it:
    python phase-02-data-engineering/exercises/01_sqlite_basics.py

What success looks like:
    Prints the created tables' row counts and the revenue-per-product
    results, then:
        All checks passed!

If this fails:
    - `NotImplementedError: TODO ...` -> implement the TODO functions below
      in order; each docstring has the exact SQL and rules.
    - `sqlite3.OperationalError: no such table` -> a table wasn't created
      before you tried to insert into it or query it -- check
      `create_tables` ran first.
    - `AssertionError` on the revenue check -> double-check your JOIN
      condition (`orders.product_id = products.product_id`) and that you
      multiplied `quantity * price` before summing, not summed each
      column separately.
"""

import sqlite3


def create_tables(conn: sqlite3.Connection) -> None:
    """
    TODO 1: Create two tables on `conn`: `products` and `orders`.

    Rules:
      - `products` columns: `product_id` (INTEGER, PRIMARY KEY), `name`
        (TEXT, NOT NULL), `price` (REAL, NOT NULL).
      - `orders` columns: `order_id` (INTEGER, PRIMARY KEY), `product_id`
        (INTEGER, NOT NULL, references `products.product_id`), `quantity`
        (INTEGER, NOT NULL).
      - Use `conn.execute("CREATE TABLE ...")` for each table, then
        `conn.commit()`.

    Hints:
      - `conn.execute("CREATE TABLE products (product_id INTEGER PRIMARY "
        "KEY, name TEXT NOT NULL, price REAL NOT NULL)")`
      - A `FOREIGN KEY (product_id) REFERENCES products(product_id)` clause
        in the `orders` CREATE TABLE is good practice, but sqlite3 doesn't
        enforce it unless you separately turn on
        `PRAGMA foreign_keys = ON` -- you don't need that pragma for this
        exercise, just declare the column.
    """
    raise NotImplementedError("TODO 1: implement create_tables with CREATE TABLE statements")


def insert_products(conn: sqlite3.Connection, products: list[tuple[int, str, float]]) -> None:
    """
    TODO 2: Insert every row in `products` (each a
    `(product_id, name, price)` tuple) into the `products` table.

    Rules:
      - Use a PARAMETERIZED query with `?` placeholders -- never build the
        SQL string with f-strings/`.format()`/`%`, even though these are
        trusted sample values here. This is the exact habit that prevents
        SQL injection once real (untrusted) input reaches this code.
      - `conn.executemany("INSERT INTO products (product_id, name, price) "
        "VALUES (?, ?, ?)", products)` inserts every tuple in one call.
      - Call `conn.commit()` after inserting.

    Hints:
      - `executemany` takes the query once and a list of parameter tuples
        -- it runs the same parameterized statement once per tuple.
    """
    raise NotImplementedError("TODO 2: implement insert_products using executemany with ? placeholders")


def insert_orders(conn: sqlite3.Connection, orders: list[tuple[int, int, int]]) -> None:
    """
    TODO 3: Insert every row in `orders` (each an
    `(order_id, product_id, quantity)` tuple) into the `orders` table.

    Rules:
      - Same pattern as TODO 2: parameterized `executemany`, then
        `conn.commit()`.

    Hints:
      - `conn.executemany("INSERT INTO orders (order_id, product_id, "
        "quantity) VALUES (?, ?, ?)", orders)`
    """
    raise NotImplementedError("TODO 3: implement insert_orders using executemany with ? placeholders")


def find_product_id(conn: sqlite3.Connection, name: str) -> int | None:
    """
    TODO 4: Look up a product's `product_id` by its exact `name`. Return
    the ID as an `int`, or `None` if no product has that name.

    Rules:
      - Use a PARAMETERIZED `SELECT` -- `name` here stands in for input
        that, in a real app, would come from a user (a search box, an API
        request body). Never do
        `f"SELECT product_id FROM products WHERE name = '{name}'"` --
        that's the textbook SQL-injection-vulnerable pattern.
      - `conn.execute("SELECT product_id FROM products WHERE name = ?",
        (name,))` -- note the trailing comma: `(name,)` is a 1-element
        tuple, not `(name)` which is just `name` in parentheses.
      - `.fetchone()` returns a single row as a tuple (e.g. `(2,)`), or
        `None` if nothing matched. Return `row[0]` if `row` is not `None`,
        else `None`.

    Hints:
      - `cursor = conn.execute(...); row = cursor.fetchone(); return row[0]
        if row else None`
    """
    raise NotImplementedError("TODO 4: implement find_product_id using a parameterized SELECT")


def revenue_per_product(conn: sqlite3.Connection) -> list[tuple[str, float]]:
    """
    TODO 5: Return total revenue (quantity * price, summed) for each
    product, as a list of `(name, revenue)` tuples sorted by revenue
    descending (highest revenue first).

    Rules:
      - JOIN `orders` to `products` on `orders.product_id =
        products.product_id` -- this is the SQL equivalent of looking up
        each order's product before you can know its price (same idea as
        a Mongoose `.populate()` or a manual lookup join in JavaScript).
      - GROUP BY product name, aggregate with
        `SUM(orders.quantity * products.price)`.
      - Wrap the SUM in `ROUND(..., 2)` in the SQL itself -- floating-point
        multiplication can leave tiny binary noise (e.g.
        `149.84999999999997` instead of `149.85`), and rounding in SQL
        avoids that entirely rather than rounding again in Python.
      - `ORDER BY revenue DESC` in the query does the sorting for you --
        don't sort the Python list yourself afterward.
      - Full query:
            SELECT p.name, ROUND(SUM(o.quantity * p.price), 2) AS revenue
            FROM orders o
            JOIN products p ON o.product_id = p.product_id
            GROUP BY p.name
            ORDER BY revenue DESC
      - Return `cursor.fetchall()` as-is (a list of tuples) -- sqlite3
        already gives you `(name, revenue)` tuples in that shape.

    Hints:
      - `cursor = conn.execute(query); return cursor.fetchall()`
    """
    raise NotImplementedError(
        "TODO 5: implement revenue_per_product using a JOIN, GROUP BY, and ORDER BY"
    )


if __name__ == "__main__":
    print("=== SQLite basics self-check ===\n")

    # `:memory:` creates a database that lives only in RAM (Random Access
    # Memory) for this process -- perfect for a self-contained exercise
    # that shouldn't leave a file behind.
    connection = sqlite3.connect(":memory:")

    create_tables(connection)
    print("OK created products and orders tables")

    PRODUCTS = [
        (1, "Widget", 9.99),
        (2, "Gadget", 19.99),
        (3, "Gizmo", 4.99),
    ]
    insert_products(connection, PRODUCTS)
    print(f"OK inserted {len(PRODUCTS)} products")

    ORDERS = [
        (1, 1, 10),  # Widget x10
        (2, 1, 5),   # Widget x5
        (3, 2, 3),   # Gadget x3
        (4, 3, 20),  # Gizmo x20
        (5, 2, 2),   # Gadget x2
        (6, 3, 10),  # Gizmo x10
    ]
    insert_orders(connection, ORDERS)
    print(f"OK inserted {len(ORDERS)} orders")

    gadget_id = find_product_id(connection, "Gadget")
    assert gadget_id == 2, f"Expected Gadget's product_id to be 2, got {gadget_id}"
    print(f"OK find_product_id('Gadget') -> {gadget_id}")

    missing_id = find_product_id(connection, "Sprocket")
    assert missing_id is None, f"Expected None for an unknown product, got {missing_id}"
    print("OK find_product_id returns None for an unknown product name")

    revenue = revenue_per_product(connection)
    print(f"Revenue per product: {revenue}")

    expected = [("Widget", 149.85), ("Gizmo", 149.7), ("Gadget", 99.95)]
    assert revenue == expected, f"Expected {expected}, got {revenue}"
    print("OK revenue_per_product matches expected values, sorted descending")

    connection.close()

    print("\nAll checks passed!")

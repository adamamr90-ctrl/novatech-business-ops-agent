from langchain_core.tools import tool
import sqlglot
from sqlglot import exp
import config
import sqlite3

@tool
def query_database(sql_query: str) -> str:
    """
    Run a read-only SQL SELECT query against the business SQLite database and
    return the matching rows. Use this tool ONLY for questions about customers,
    products, and orders. Do NOT use it for company policies or general questions.

    DATABASE SCHEMA (SQLite)

    CUSTOMERS
        customer_id  INTEGER  PRIMARY KEY
        name         TEXT
        email        TEXT     (unique)
        tier         TEXT     ('VIP' or 'Standard')

    PRODUCTS
        product_id   INTEGER  PRIMARY KEY
        name         TEXT
        category     TEXT     ('Accessories', 'Audio', 'Displays', 'Peripherals')
        price        REAL     (price per unit, always > 0)
        stock        INTEGER  (units in stock; 0 means out of stock)

    ORDERS
        order_id      INTEGER  PRIMARY KEY
        customer_id   INTEGER  FOREIGN KEY -> CUSTOMERS.customer_id
        product_id    INTEGER  FOREIGN KEY -> PRODUCTS.product_id
        quantity      INTEGER  (always > 0)
        total_amount  REAL     (price * quantity at the time of the order)
        status        TEXT     ('Delivered', 'Pending', 'Cancelled', 'Returned')
        order_date    TEXT     (ISO format 'YYYY-MM-DD')

    RELATIONSHIPS
        - Each order belongs to ONE customer and contains ONE product.
        - To get customer or product names for orders, JOIN on
          ORDERS.customer_id = CUSTOMERS.customer_id and
          ORDERS.product_id = PRODUCTS.product_id.
        - Some customers have never placed an order; use LEFT JOIN to include them.

    RULES AND LIMITS
        - Only a single SELECT statement is allowed. INSERT, UPDATE, DELETE,
          DROP, and multiple statements (separated by ';') are rejected.
        - The database is read-only; no data can be modified.
        - Use the exact values listed above for 'tier', 'status', and 'category'
          (case-sensitive, e.g. 'VIP', not 'vip').
        - Dates are stored as text, so use SQLite date functions, e.g.
          date('now', '-30 days'), for date filtering.
        - If a query fails, the error message is returned. Read it, fix the
          query (e.g. a wrong column name), and try again.

    Args:
        sql_query: A single valid SQLite SELECT statement.

    Returns:
        The query result rows as a string, or an error message if the query
        is rejected or fails.

    Example:
        query_database(
            "SELECT c.name, p.name, o.quantity, o.status "
            "FROM ORDERS o "
            "JOIN CUSTOMERS c ON o.customer_id = c.customer_id "
            "JOIN PRODUCTS p ON o.product_id = p.product_id "
            "WHERE c.tier = 'VIP' AND o.status = 'Delivered'"
        )
    """
    conn = None
    try:
        parsed = sqlglot.parse(sql_query, read="sqlite")
        if len(parsed) != 1:
            return "Error: Only a single SELECT statement is allowed."
        if not isinstance(parsed[0], exp.Select):
            return "Error: Only SELECT statements are allowed."

        conn = sqlite3.connect(f"file:{config.DB_PATH}?mode=ro", uri=True)
        cursor = conn.cursor()

        cursor.execute(sql_query)

        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]

        if not rows:
            return "No results found."
        result_str = ", ".join(columns) + "\n" + "\n".join([str(row) for row in rows])
        return result_str
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    # Example usage of the query_database tool
    print(query_database.invoke("DELETE FROM ORDERS"))
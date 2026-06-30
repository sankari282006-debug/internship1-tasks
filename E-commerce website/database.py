import sqlite3

DB_NAME = "ecommerce.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image_url TEXT,
            category TEXT,
            stock INTEGER DEFAULT 0
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS cart (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            address TEXT,
            status TEXT DEFAULT 'Placed',
            payment_status TEXT DEFAULT 'Pending',
            payment_method TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    """)

    conn.commit()

    c.execute("SELECT COUNT(*) FROM products")
    if c.fetchone()[0] == 0:
        sample_products = [
            ("Wireless Mouse", "Ergonomic wireless mouse with USB receiver", 599.0, "https://via.placeholder.com/300x300?text=Mouse", "Electronics", 50),
            ("Mechanical Keyboard", "RGB backlit mechanical keyboard", 2499.0, "https://via.placeholder.com/300x300?text=Keyboard", "Electronics", 30),
            ("Cotton T-Shirt", "Plain round neck cotton t-shirt", 399.0, "https://via.placeholder.com/300x300?text=T-Shirt", "Clothing", 100),
            ("Running Shoes", "Lightweight running shoes", 1999.0, "https://via.placeholder.com/300x300?text=Shoes", "Footwear", 40),
            ("Coffee Mug", "Ceramic coffee mug 350ml", 249.0, "https://via.placeholder.com/300x300?text=Mug", "Home", 80),
            ("Backpack", "Water resistant 30L backpack", 1299.0, "https://via.placeholder.com/300x300?text=Backpack", "Accessories", 25),
            ("Notebook Set", "Pack of 3 ruled notebooks", 199.0, "https://via.placeholder.com/300x300?text=Notebook", "Stationery", 150),
            ("Bluetooth Speaker", "Portable bluetooth speaker", 1799.0, "https://via.placeholder.com/300x300?text=Speaker", "Electronics", 35),
        ]
        c.executemany(
            "INSERT INTO products (name, description, price, image_url, category, stock) VALUES (?, ?, ?, ?, ?, ?)",
            sample_products
        )
        conn.commit()

    c.execute("SELECT COUNT(*) FROM users WHERE is_admin = 1")
    if c.fetchone()[0] == 0:
        from werkzeug.security import generate_password_hash
        c.execute(
            "INSERT INTO users (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
            ("Admin", "admin@shop.com", generate_password_hash("admin123"), 1)
        )
        conn.commit()

    conn.close()


if __name__ == "__main__":
    init_db()
    print("Database initialized with sample products.")
    print("Admin login -> email: admin@shop.com password: admin123")
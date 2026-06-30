from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db
from functools import wraps

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

init_db()


# ---------- helpers ----------

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Admin access only.")
            return redirect(url_for("index"))
        return f(*args, **kwargs)
    return wrapper


def cart_count():
    if "user_id" not in session:
        return 0
    conn = get_db()
    row = conn.execute(
        "SELECT COALESCE(SUM(quantity), 0) AS total FROM cart WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()
    conn.close()
    return row["total"]


@app.context_processor
def inject_cart_count():
    return {"cart_count": cart_count()}


# ---------- auth ----------

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("Email already registered.")
            conn.close()
            return redirect(url_for("register"))

        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, generate_password_hash(password))
        )
        conn.commit()
        conn.close()
        flash("Registration successful. Please login.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["is_admin"] = bool(user["is_admin"])
            flash("Logged in successfully.")
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password.")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.")
    return redirect(url_for("index"))


# ---------- product catalog ----------

@app.route("/")
def index():
    conn = get_db()
    category = request.args.get("category")
    search = request.args.get("q")

    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)
    if search:
        query += " AND name LIKE ?"
        params.append(f"%{search}%")

    products = conn.execute(query, params).fetchall()
    categories = conn.execute("SELECT DISTINCT category FROM products").fetchall()
    conn.close()

    return render_template("index.html", products=products, categories=categories,
                            selected_category=category, search=search or "")


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    conn = get_db()
    product = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    if not product:
        flash("Product not found.")
        return redirect(url_for("index"))
    return render_template("product.html", product=product)


# ---------- cart ----------

@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
@login_required
def add_to_cart(product_id):
    quantity = int(request.form.get("quantity", 1))
    conn = get_db()

    existing = conn.execute(
        "SELECT * FROM cart WHERE user_id = ? AND product_id = ?",
        (session["user_id"], product_id)
    ).fetchone()

    if existing:
        conn.execute(
            "UPDATE cart SET quantity = quantity + ? WHERE id = ?",
            (quantity, existing["id"])
        )
    else:
        conn.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
            (session["user_id"], product_id, quantity)
        )

    conn.commit()
    conn.close()
    flash("Added to cart.")
    return redirect(url_for("index"))


@app.route("/cart")
@login_required
def cart():
    conn = get_db()
    items = conn.execute("""
        SELECT cart.id AS cart_id, cart.quantity, products.id AS product_id,
               products.name, products.price, products.image_url, products.stock
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()
    conn.close()

    total = sum(item["price"] * item["quantity"] for item in items)
    return render_template("cart.html", items=items, total=total)


@app.route("/update_cart/<int:cart_id>", methods=["POST"])
@login_required
def update_cart(cart_id):
    quantity = int(request.form.get("quantity", 1))
    conn = get_db()
    if quantity <= 0:
        conn.execute("DELETE FROM cart WHERE id = ? AND user_id = ?", (cart_id, session["user_id"]))
    else:
        conn.execute(
            "UPDATE cart SET quantity = ? WHERE id = ? AND user_id = ?",
            (quantity, cart_id, session["user_id"])
        )
    conn.commit()
    conn.close()
    return redirect(url_for("cart"))


@app.route("/remove_from_cart/<int:cart_id>")
@login_required
def remove_from_cart(cart_id):
    conn = get_db()
    conn.execute("DELETE FROM cart WHERE id = ? AND user_id = ?", (cart_id, session["user_id"]))
    conn.commit()
    conn.close()
    flash("Item removed from cart.")
    return redirect(url_for("cart"))


# ---------- checkout and mock payment ----------

@app.route("/checkout", methods=["GET", "POST"])
@login_required
def checkout():
    conn = get_db()
    items = conn.execute("""
        SELECT cart.quantity, products.id AS product_id, products.name,
               products.price, products.stock
        FROM cart
        JOIN products ON cart.product_id = products.id
        WHERE cart.user_id = ?
    """, (session["user_id"],)).fetchall()

    if not items:
        conn.close()
        flash("Your cart is empty.")
        return redirect(url_for("cart"))

    total = sum(item["price"] * item["quantity"] for item in items)

    if request.method == "POST":
        address = request.form["address"]
        session["checkout_address"] = address
        session["checkout_total"] = total
        conn.close()
        return redirect(url_for("payment"))

    conn.close()
    return render_template("checkout.html", items=items, total=total)


@app.route("/payment", methods=["GET", "POST"])
@login_required
def payment():
    if "checkout_total" not in session:
        return redirect(url_for("cart"))

    total = session["checkout_total"]

    if request.method == "POST":
        method = request.form.get("payment_method", "Mock UPI")
        result = request.form.get("result", "success")

        conn = get_db()
        items = conn.execute("""
            SELECT cart.product_id, cart.quantity, products.name, products.price
            FROM cart
            JOIN products ON cart.product_id = products.id
            WHERE cart.user_id = ?
        """, (session["user_id"],)).fetchall()

        if result == "fail":
            conn.close()
            flash("Payment failed. Please try again.")
            return redirect(url_for("payment"))

        cur = conn.execute(
            "INSERT INTO orders (user_id, total_amount, address, status, payment_status, payment_method) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (session["user_id"], total, session.get("checkout_address", ""), "Placed", "Paid", method)
        )
        order_id = cur.lastrowid

        for item in items:
            conn.execute(
                "INSERT INTO order_items (order_id, product_id, product_name, quantity, price) "
                "VALUES (?, ?, ?, ?, ?)",
                (order_id, item["product_id"], item["name"], item["quantity"], item["price"])
            )
            conn.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ?",
                (item["quantity"], item["product_id"])
            )

        conn.execute("DELETE FROM cart WHERE user_id = ?", (session["user_id"],))
        conn.commit()
        conn.close()

        session.pop("checkout_total", None)
        session.pop("checkout_address", None)

        return redirect(url_for("order_success", order_id=order_id))

    return render_template("payment.html", total=total)


@app.route("/order_success/<int:order_id>")
@login_required
def order_success(order_id):
    conn = get_db()
    order = conn.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?",
        (order_id, session["user_id"])
    ).fetchone()
    conn.close()
    if not order:
        return redirect(url_for("index"))
    return render_template("order_success.html", order=order)


# ---------- order management (user) ----------

@app.route("/orders")
@login_required
def orders():
    conn = get_db()
    user_orders = conn.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
        (session["user_id"],)
    ).fetchall()
    conn.close()
    return render_template("orders.html", orders=user_orders)


@app.route("/order/<int:order_id>")
@login_required
def order_detail(order_id):
    conn = get_db()
    order = conn.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?",
        (order_id, session["user_id"])
    ).fetchone()
    if not order:
        conn.close()
        flash("Order not found.")
        return redirect(url_for("orders"))

    items = conn.execute(
        "SELECT * FROM order_items WHERE order_id = ?", (order_id,)
    ).fetchall()
    conn.close()
    return render_template("order_detail.html", order=order, items=items)


# ---------- order management (admin) ----------

@app.route("/admin/orders")
@admin_required
def admin_orders():
    conn = get_db()
    all_orders = conn.execute("""
        SELECT orders.*, users.name AS customer_name, users.email
        FROM orders
        JOIN users ON orders.user_id = users.id
        ORDER BY orders.created_at DESC
    """).fetchall()
    conn.close()
    return render_template("admin_orders.html", orders=all_orders)


@app.route("/admin/order/<int:order_id>/status", methods=["POST"])
@admin_required
def update_order_status(order_id):
    new_status = request.form["status"]
    conn = get_db()
    conn.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
    conn.commit()
    conn.close()
    flash("Order status updated.")
    return redirect(url_for("admin_orders"))


if __name__ == "__main__":
    app.run(debug=True)
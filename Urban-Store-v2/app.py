
from functools import wraps
from flask import abort
from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request, redirect, url_for, session, flash
from models import db, Product, User, CartItem, Order, OrderItem, LoginSession
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re
import secrets
import hmac
import time
from datetime import timedelta
from threading import Lock
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("HTTPS_ONLY") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    MAX_CONTENT_LENGTH=64 * 1024,
)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///shop.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# Synchronizer tokens protect every state-changing request, including login.
@app.context_processor
def csrf_context():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return {"csrf_token": session["csrf_token"]}


@app.before_request
def security_checks():
    if session.get("user_id") is not None:
        user = db.session.get(User, session["user_id"])
        session_id = session.get("session_id")

        login_session = (
            db.session.get(LoginSession, session_id)
            if session_id else None
        )

        if (
            user is None
            or login_session is None
            or login_session.user_id != session["user_id"]
        ):
            session.clear()
        else:
            session["role"] = user.role

    if request.method not in ("GET", "HEAD", "OPTIONS"):
        expected = session.get("csrf_token", "")
        supplied = request.form.get("csrf_token", "")

        if not expected or not hmac.compare_digest(
            expected.encode(), supplied.encode()
        ):
            abort(400, description="Invalid CSRF token.")


@app.after_request
def security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'none'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if app.config["SESSION_COOKIE_SECURE"]:
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
    return response


# Bounded, process-local throttling; use a shared limiter for multi-worker hosting.
_attempts = {}
_attempt_lock = Lock()


def allow_attempt(kind, limit, window=300):
    now = time.monotonic()
    key = (kind, request.remote_addr or "unknown")
    with _attempt_lock:
        for old_key, (_, expires) in list(_attempts.items()):
            if expires <= now:
                del _attempts[old_key]
        if key not in _attempts and len(_attempts) >= 10000:
            return False
        count, expires = _attempts.get(key, (0, now + window))
        if count >= limit:
            return False
        _attempts[key] = (count + 1, expires)
        return True


DUMMY_HASH = generate_password_hash(secrets.token_urlsafe(32))


def admin_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return redirect(url_for("login"))

        user = db.session.get(User, session["user_id"])

        if not user or user.role != "admin":
            abort(403)

        return function(*args, **kwargs)

    return wrapper


@app.route("/")
def home():
    products = Product.query.all()
    return render_template("index.html", products=products)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if not allow_attempt("register", 10):
            abort(429)
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not (1 <= len(username) <= 80 and len(email) <= 120 and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) and 12 <= len(password) <= 128):
            flash("Enter a valid username and email, and a password of 12–128 characters.")
            return redirect(url_for("register"))

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            flash("Username or email already exists.")
            return redirect(url_for("register"))

        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role="customer"
        )

        db.session.add(new_user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Unable to create account.")
            return redirect(url_for("register"))

        flash("Account created successfully.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not allow_attempt("login", 10):
            abort(429)

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if len(email) > 120 or len(password) > 128:
            abort(400)

        user = User.query.filter_by(email=email).first()
        valid = check_password_hash(
            user.password_hash if user else DUMMY_HASH,
            password
        )

        if user and valid:
            old_session_id = session.get("session_id")

            if old_session_id:
                old_session = db.session.get(
                    LoginSession, old_session_id
                )

                if old_session:
                    db.session.delete(old_session)

            session_id = secrets.token_hex(32)

            login_session = LoginSession(
                id=session_id,
                user_id=user.id
            )

            db.session.add(login_session)
            db.session.commit()

            session.clear()
            session.permanent = True
            session["session_id"] = session_id
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role

            return redirect(url_for("home"))

        flash("Invalid email or password.")

    return render_template("login.html")



@app.route("/logout", methods=["POST"])
def logout():
    session_id = session.get("session_id")

    if session_id:
        login_session = db.session.get(
            LoginSession, session_id
        )

        if login_session:
            db.session.delete(login_session)
            db.session.commit()

    session.clear()
    return redirect(url_for("home"))


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    product = db.get_or_404(Product, product_id)

    cart_item = CartItem.query.filter_by(
        user_id=session["user_id"],
        product_id=product_id
    ).first()

    current_quantity = cart_item.quantity if cart_item else 0

    if current_quantity >= product.stock:
        flash("Not enough stock available.")
        return redirect(url_for("home"))

    if cart_item:
        cart_item.quantity += 1
    else:
        cart_item = CartItem(
            user_id=session["user_id"],
            product_id=product_id,
            quantity=1
        )
        db.session.add(cart_item)

    db.session.commit()

    flash("Product added to your cart.")
    return redirect(url_for("home"))

@app.route("/cart")
def cart():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    items = db.session.query(CartItem, Product).join(
        Product, CartItem.product_id == Product.id
    ).filter(
        CartItem.user_id == session["user_id"]
    ).all()

    total = sum(
        item.quantity * product.price
        for item, product in items
    )

    return render_template(
        "cart.html",
        items=items,
        total=total
    )


@app.route("/cart/update/<int:item_id>", methods=["POST"])
def update_cart(item_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    item = CartItem.query.filter_by(
        id=item_id,
        user_id=session["user_id"]
    ).first_or_404()

    quantity = request.form.get("quantity", type=int)
    product = db.get_or_404(Product, item.product_id)

    if quantity is None or quantity < 1:
        flash("Invalid quantity.")
    elif quantity > product.stock:
        flash("Not enough stock available.")
    else:
        item.quantity = quantity
        db.session.commit()
        flash("Cart updated.")

    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:item_id>", methods=["POST"])
def remove_from_cart(item_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    item = CartItem.query.filter_by(
        id=item_id,
        user_id=session["user_id"]
    ).first_or_404()

    db.session.delete(item)
    db.session.commit()

    flash("Product removed from cart.")
    return redirect(url_for("cart"))


@app.route("/checkout", methods=["POST"])
def checkout():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    if db.engine.dialect.name == "sqlite":
        db.session.rollback()
        db.session.execute(text("BEGIN IMMEDIATE"))

    items = CartItem.query.filter_by(
        user_id=session["user_id"]
    ).all()

    if not items:
        flash("Your cart is empty.")
        return redirect(url_for("cart"))

    total = 0

    for item in items:
        product = db.session.get(Product, item.product_id)

        if not product or item.quantity < 1 or item.quantity > product.stock:
            flash("Some items are unavailable.")
            return redirect(url_for("cart"))

        total += product.price * item.quantity

    order = Order(
        user_id=session["user_id"],
        total_price=total,
        status="Confirmed"
    )

    db.session.add(order)
    db.session.flush()

    for item in items:
        product = db.session.get(Product, item.product_id)

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item.quantity,
            unit_price=product.price
        )

        product.stock -= item.quantity

        db.session.add(order_item)
        db.session.delete(item)

    db.session.commit()

    flash("Order placed successfully!")
    return redirect(url_for("orders"))


@app.route("/orders")
def orders():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user_orders = Order.query.filter_by(
        user_id=session["user_id"]
    ).order_by(Order.created_at.desc()).all()

    return render_template(
        "orders.html",
        orders=user_orders
    )


@app.route("/orders/<int:order_id>")
def order_details(order_id):
    if not session.get("user_id"):
        return redirect(url_for("login"))

    order = Order.query.filter_by(
        id=order_id,
        user_id=session["user_id"]
    ).first_or_404()

    items = db.session.query(OrderItem, Product).join(
        Product, OrderItem.product_id == Product.id
    ).filter(
        OrderItem.order_id == order.id
    ).all()

    return render_template(
        "order_details.html",
        order=order,
        items=items
    )


@app.route("/admin")
@admin_required
def admin_dashboard():
    products = Product.query.all()
    users = User.query.all()
    orders = Order.query.all()

    return render_template(
        "admin.html",
        products=products,
        users=users,
        orders=orders
    )


def get_product_data():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    raw_price = request.form.get("price", "").strip()
    raw_stock = request.form.get("stock", "").strip()

    # Validate required text fields.
    if not name or len(name) > 100:
        return None

    if not description or len(description) > 2000:
        return None

    # Only accept standard decimal prices.
    if not re.fullmatch(r"[0-9]{1,8}(\.[0-9]{1,2})?", raw_price):
        return None

    # Only accept non-negative whole numbers for stock.
    if not re.fullmatch(r"[0-9]{1,10}", raw_stock):
        return None

    try:
        price = Decimal(raw_price)
        stock = int(raw_stock)
    except (InvalidOperation, ValueError):
        return None

    if not price.is_finite():
        return None

    if price < 0 or price > Decimal("99999999.99"):
        return None

    if stock < 0 or stock > 2147483647:
        return None

    return {
        "name": name,
        "description": description,
        "price": price.quantize(Decimal("0.01")),
        "stock": stock
    }


@app.route("/admin/products/add", methods=["POST"])
@admin_required
def admin_add_product():
    data = get_product_data()

    if data is None:
        flash(
    "Invalid product information. Enter a product name "
    "and description, a non-negative price with up to "
    "two decimal places, and a valid whole-number stock quantity."
)
        return redirect(url_for("admin_dashboard"))

    product = Product(**data)

    db.session.add(product)
    db.session.commit()

    flash("Product added successfully.")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/products/edit/<int:product_id>",
           methods=["GET", "POST"])
@admin_required
def admin_edit_product(product_id):
    product = db.get_or_404(Product, product_id)

    if request.method == "POST":
        data = get_product_data()

        if data is None:
            flash(
    "Invalid product information. Enter a product name "
    "and description, a non-negative price with up to "
    "two decimal places, and a valid whole-number stock quantity."
)
            return redirect(url_for(
                "admin_edit_product",
                product_id=product.id
            ))

        product.name = data["name"]
        product.description = data["description"]
        product.price = data["price"]
        product.stock = data["stock"]

        db.session.commit()

        flash("Product updated successfully.")
        return redirect(url_for("admin_dashboard"))

    return render_template(
        "edit_product.html",
        product=product
    )

@app.route("/admin/products/delete/<int:product_id>",
           methods=["POST"])
@admin_required
def admin_delete_product(product_id):
    product = db.get_or_404(Product, product_id)

    existing_order = OrderItem.query.filter_by(
        product_id=product_id
    ).first()

    existing_cart = CartItem.query.filter_by(
        product_id=product_id
    ).first()

    if existing_order or existing_cart:
        flash("Cannot delete a product linked to a cart or order.")
        return redirect(url_for("admin_dashboard"))

    db.session.delete(product)
    db.session.commit()

    flash("Product deleted successfully.")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/orders/update/<int:order_id>",
           methods=["POST"])
@admin_required
def admin_update_order(order_id):
    order = db.get_or_404(Order, order_id)

    status = request.form.get("status")

    allowed_statuses = [
        "Pending",
        "Confirmed",
        "Shipped",
        "Delivered"
    ]

    if status not in allowed_statuses:
        flash("Invalid order status.")
    else:
        order.status = status
        db.session.commit()
        flash("Order status updated.")

    return redirect(url_for("admin_dashboard"))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

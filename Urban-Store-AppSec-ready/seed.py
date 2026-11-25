
from app import app
from models import db, Product

products = [
    Product(
        name="Classic White T-Shirt",
        description="Comfortable everyday cotton t-shirt.",
        price=19.99,
        stock=50
    ),
    Product(
        name="Black Hoodie",
        description="Premium oversized black hoodie.",
        price=44.99,
        stock=30
    ),
    Product(
        name="Cargo Trousers",
        description="Relaxed fit cargo trousers.",
        price=39.99,
        stock=25
    ),
    Product(
        name="White Sneakers",
        description="Minimal everyday sneakers.",
        price=59.99,
        stock=20
    ),
    Product(
        name="Denim Jacket",
        description="Classic blue denim jacket.",
        price=69.99,
        stock=15
    ),
    Product(
        name="Black Cap",
        description="Adjustable black baseball cap.",
        price=14.99,
        stock=40
    )
]

with app.app_context():
    if Product.query.count() == 0:
        db.session.add_all(products)
        db.session.commit()
        print("Products added successfully!")
    else:
        print("Database already contains products.")

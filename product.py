import json

from redis_db import r
from schemas import Product


def load_products():

    data = r.get("products")

    if data:
        return json.loads(data)

    products = [
        {"id": 1, "name": "Laptop", "price": 60000, "stock": 10},
        {"id": 2, "name": "Phone", "price": 25000, "stock": 15},
        {"id": 3, "name": "Mouse", "price": 500, "stock": 30},
        {"id": 4, "name": "Keyboard", "price": 1200, "stock": 20},
        {"id": 5, "name": "Monitor", "price": 15000, "stock": 8},
    ]

    r.set("products", json.dumps(products))

    return products


def save_products(products):
    r.set("products", json.dumps(products))


def show_products():
    return load_products()


def search_product(keyword):

    products = load_products()

    keyword = keyword.lower()

    result = []

    for product in products:
        if keyword in product["name"].lower():
            result.append(product)

    return result


def get_product(pid):

    products = load_products()

    for product in products:
        if product["id"] == pid:
            return product

    return None


def add_product(pid, name, price, stock, image=None):
    products = load_products()

    if any(p["id"] == pid for p in products):
        return {"message": f"Product ID {pid} already exists"}

    new_product = Product(
        id=pid,
        name=name,
        price=price,
        stock=stock,
        image=image
    )
    products.append(new_product.model_dump())
    save_products(products)
    return {
        "message": "Product Added Successfully",
        "product": new_product.model_dump()
    }

def update_product(pid, name=None, price=None, stock=None, image=None):
    products = load_products()
    for product in products:
        if product["id"] == pid:
            if name:
                product["name"] = name
            if price is not None:
                product["price"] = price
            if stock is not None:
                product["stock"] = stock
            if image:
                product["image"] = image
            save_products(products)
            return {
                "message": "Product Updated Successfully",
                "product": product
            }
    return {"message": "Product Not Found"}

def delete_product(pid):

    products = load_products()

    for product in products:

        if product["id"] == pid:

            products.remove(product)

            save_products(products)

            return {"message": "Product Deleted Successfully"}

    return {"message": "Product Not Found"}
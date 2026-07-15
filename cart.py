import json

from redis_db import r
from product import get_product, load_products, save_products
from schemas import CartItem


def load_cart(username):
    data = r.get(f"cart:{username}")

    if data:
        return json.loads(data)

    return []


def save_cart(username, cart):
    r.set(f"cart:{username}", json.dumps(cart))


def add_to_cart(username, pid):

    cart = load_cart(username)

    products = load_products()

    product = None
    for p in products:
        if p["id"] == pid:
            product = p
            break

    if product is None:
        return {"success": False, "message": "Product Not Found"}

    if product["stock"] <= 0:
        return {"success": False, "message": "Out of Stock"}

    for item in cart:

        if item["id"] == pid:
            item["quantity"] += 1
            product["stock"] -= 1
            save_cart(username, cart)
            save_products(products)

            return {
                "success": True,
                "message": "Quantity Updated"
            }

    new_item = CartItem(
        id=product["id"],
        name=product["name"],
        price=product["price"],
        quantity=1
    )

    cart.append(new_item.model_dump())

    product["stock"] -= 1

    save_cart(username, cart)
    save_products(products)

    return {
        "success": True,
        "message": "Product Added Successfully"
    }


def view_cart(username):

    cart = load_cart(username)

    if not cart:
        return {
            "success": False,
            "message": "Cart is Empty"
        }

    total = 0

    for item in cart:
        total += item["price"] * item["quantity"]

    return {
        "success": True,
        "cart": cart,
        "total": total
    }


def remove_from_cart(username, pid):

    cart = load_cart(username)

    if not cart:
        return {
            "success": False,
            "message": "Cart is Empty"
        }

    for item in cart:

        if item["id"] == pid:

            products = load_products()

            for product in products:
                if product["id"] == pid:
                    product["stock"] += item["quantity"]
                    save_products(products)
                    break

            cart.remove(item)

            save_cart(username, cart)

            return {
                "success": True,
                "message": "Product Removed Successfully"
            }

    return {
        "success": False,
        "message": "Product Not Found"
    }


def checkout(username):

    cart = load_cart(username)

    if not cart:
        return {
            "success": False,
            "message": "Cart is Empty"
        }

    total = 0

    for item in cart:
        total += item["price"] * item["quantity"]

    r.delete(f"cart:{username}")

    return {
        "success": True,
        "message": "Order Placed Successfully",
        "total": total
    }


def view_all_carts():

    carts = {}

    for key in r.keys("cart:*"):

        username = key.split(":")[1]

        carts[username] = load_cart(username)

    return carts
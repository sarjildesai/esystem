import json

from redis_db import r
from cart import load_cart


def get_next_order_id():
    current = r.get("order_id_counter")
    next_id = int(current) + 1 if current else 1
    r.set("order_id_counter", str(next_id))
    return next_id


def load_orders(username):
    data = r.get(f"orders:{username}")
    if data:
        return json.loads(data)
    return []


def save_orders(username, orders):
    r.set(f"orders:{username}", json.dumps(orders))


def place_order(username):
    cart = load_cart(username)

    if not cart:
        return {"success": False, "message": "Cart is Empty"}

    total = 0
    items = []

    for item in cart:
        total += item["price"] * item["quantity"]
        items.append({
            "id": item["id"],
            "name": item["name"],
            "price": item["price"],
            "quantity": item["quantity"]
        })

    order = {
        "order_id": get_next_order_id(),
        "customer": username,
        "items": items,
        "total": total,
        "status": "Pending"
    }

    orders = load_orders(username)
    orders.append(order)
    save_orders(username, orders)

    r.delete(f"cart:{username}")

    return {"success": True, "message": "Order Placed Successfully", "order": order}


def view_orders(username):
    orders = load_orders(username)

    if not orders:
        return {"success": False, "message": "No Orders Found"}

    return {"success": True, "orders": orders}


def view_all_orders():
    all_orders = []

    for key in r.keys("orders:*"):
        username = key.split(":")[1]
        all_orders.extend(load_orders(username))

    return all_orders


def update_order_status(order_id, status):
    for key in r.keys("orders:*"):
        username = key.split(":")[1]
        orders = load_orders(username)

        for order in orders:
            if order["order_id"] == order_id:
                order["status"] = status
                save_orders(username, orders)
                return {"success": True, "message": "Order Status Updated", "order": order}

    return {"success": False, "message": "Order Not Found"}
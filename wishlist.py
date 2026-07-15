import json

from redis_db import r
from product import get_product
from schemas import WishlistItem


def load_wishlist(username):
    data = r.get(f"wishlist:{username}")
    if data:
        return json.loads(data)
    return []


def save_wishlist(username, wishlist):
    r.set(f"wishlist:{username}", json.dumps(wishlist))


def add_to_wishlist(username, pid):
    wishlist = load_wishlist(username)

    product = get_product(pid)
    if product is None:
        return {"success": False, "message": "Product Not Found"}

    for item in wishlist:
        if item["id"] == pid:
            return {"success": False, "message": "Already in Wishlist"}

    new_item = WishlistItem(
        id=product["id"],
        name=product["name"],
        price=product["price"]
    )

    wishlist.append(new_item.model_dump())
    save_wishlist(username, wishlist)

    return {"success": True, "message": "Added to Wishlist"}


def view_wishlist(username):
    wishlist = load_wishlist(username)

    if not wishlist:
        return {"success": False, "message": "Wishlist is Empty"}

    return {"success": True, "wishlist": wishlist}


def remove_from_wishlist(username, pid):
    wishlist = load_wishlist(username)

    for item in wishlist:
        if item["id"] == pid:
            wishlist.remove(item)
            save_wishlist(username, wishlist)
            return {"success": True, "message": "Removed from Wishlist"}

    return {"success": False, "message": "Product Not Found in Wishlist"}
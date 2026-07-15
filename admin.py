from product import (add_product,update_product,delete_product,show_products)

from cart import view_all_carts


def admin_dashboard():
    return {
        "message": "Welcome Admin",
        "options": [
            "Add Product",
            "Update Product",
            "Delete Product",
            "View Products",
            "View Customer Carts"
        ]
    }


def admin_add_product(name, price, stock):
    return add_product(name, price, stock)


def admin_update_product(pid, name=None, price=None, stock=None):
    return update_product(pid, name, price, stock)


def admin_delete_product(pid):
    return delete_product(pid)


def admin_view_products():
    return show_products()


def admin_view_carts():
    return view_all_carts()
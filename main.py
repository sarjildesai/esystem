import os
from urllib.parse import quote

from fastapi import FastAPI, Form, Request, UploadFile, File, Cookie
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import shutil

from auth import register, login
from product import (show_products, search_product, add_product, update_product, delete_product, get_product)
from cart import (add_to_cart, view_cart, remove_from_cart, checkout, view_all_carts)
from wishlist import add_to_wishlist, view_wishlist, remove_from_wishlist
from order import place_order, view_orders, view_all_orders, update_order_status
from schemas import RegisterUser as User


app = FastAPI(title="Esystem Website")

PAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pages")
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
UPLOAD_DIR = os.path.join(STATIC_DIR, "images")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def page(filename: str) -> FileResponse:
    return FileResponse(os.path.join(PAGES_DIR, filename))


@app.get("/")
def home():
    return page("index.html")


@app.get("/register")
def register_page():
    return page("register.html")


@app.post("/register")
def register_user(
    username: str = Form(...),
    password: str = Form(...)
):
    result = register(username, password)

    if result.get("success"):
        return RedirectResponse(url="/login?registered=1", status_code=303)

    return RedirectResponse(
        url=f"/register?error={quote(result.get('message', 'Registration failed'))}",
        status_code=303
    )


@app.get("/login")
def login_page():
    return page("login.html")


@app.post("/login")
def login_user(
    username: str = Form(...),
    password: str = Form(...)
):
    result = login(username, password)

    if result.get("success"):
        role = result["user"].get("role", "customer")
        target = "/admin" if role == "admin" else "/products"

        response = RedirectResponse(url=target, status_code=303)
        response.set_cookie(key="username", value=username, max_age=3600)
        return response

    return RedirectResponse(
        url=f"/login?error={quote(result.get('message', 'Login failed'))}",
        status_code=303
    )


@app.get("/admin")
def admin_page():
    return page("admin.html")


@app.get("/admin/products")
def admin_products():
    return show_products()


@app.get("/admin/carts")
def admin_carts():
    return view_all_carts()


@app.get("/products")
def products_page():
    return page("product.html")


@app.get("/products/{pid}")
def product_detail_page(pid: int):
    return page("product_detail.html")

@app.get("/cart")
def cart_page():
    return page("cart.html")

@app.post("/cart/add")
def cart_add(username: str = Form(...), pid: int = Form(...)):
    result = add_to_cart(username, pid)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/products?msg={msg}", status_code=303)


@app.get("/api/product")
def product():
    return show_products()


@app.get("/api/product/{pid}")
def product_detail_api(pid: int):
    result = get_product(pid)
    if result is None:
        return {"error": "Product not found"}
    return result


@app.get("/api/search")
def search(keyword: str):
    return search_product(keyword)


@app.post("/admin/upload-image")
async def upload_image(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"image_url": f"/static/images/{file.filename}"}


@app.post("/admin/add-product")
def admin_add(
    pid: int = Form(...),
    name: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    image: str = Form(None)
):
    result = add_product(pid, name, price, stock, image)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/admin?msg={msg}", status_code=303)


@app.post("/admin/update-product")
def admin_update(
    pid: int = Form(...),
    name: str = Form(None),
    price: float = Form(None),
    stock: int = Form(None),
    image: str = Form(None)
):
    result = update_product(pid, name, price, stock, image)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/admin?msg={msg}", status_code=303)


@app.post("/admin/delete-product")
def admin_delete(
    pid: int = Form(...)
):
    result = delete_product(pid)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/admin?msg={msg}", status_code=303)


@app.post("/wishlist/add")
def wishlist_add(pid: int = Form(...), username: str = Cookie(None)):
    return add_to_wishlist(username, pid)


@app.post("/wishlist/remove")
def wishlist_remove(pid: int = Form(...), username: str = Cookie(None)):
    return remove_from_wishlist(username, pid)


@app.get("/api/wishlist")
def wishlist_view(username: str = Cookie(None)):
    return view_wishlist(username)


@app.post("/order/place")
def order_place(username: str = Cookie(None)):
    return place_order(username)


@app.get("/api/orders")
def orders_view(username: str = Cookie(None)):
    return view_orders(username)


@app.get("/admin/orders")
def admin_orders():
    return view_all_orders()


@app.post("/admin/update-order-status")
def admin_update_order_status(order_id: int = Form(...), status: str = Form(...)):
    return update_order_status(order_id, status)
@app.get("/cart/{username}")
def cart_view(username: str):
    return view_cart(username)


@app.post("/cart/remove")
def cart_remove(username: str = Form(...), pid: int = Form(...)):
    result = remove_from_cart(username, pid)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/cart?msg={msg}", status_code=303)


@app.post("/checkout")
def checkout_order(username: str = Form(...)):
    result = place_order(username)
    msg = quote(result.get("message", ""))
    return RedirectResponse(url=f"/products?msg={msg}", status_code=303)
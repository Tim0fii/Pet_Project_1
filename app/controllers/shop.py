from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from app.services import ProductService, CartService, OrderService

bp = Blueprint('shop', __name__)
product_svc = ProductService()
cart_svc    = CartService()
order_svc   = OrderService()


@bp.get('/')
def index():
    repo = product_svc.repo
    products = product_svc.get_all(
        sort=request.args.get('sort', 'default'),
        colors=request.args.getlist('color'),
        chamfers=request.args.getlist('chamfer'),
    )
    tiles   = [p for p in products if p.category == 'tile']
    borders = [p for p in products if p.category == 'border']
    return render_template('main.html',
        tiles=tiles, borders=borders,
        all_colors=repo.distinct_colors(),
        all_chamfers=repo.distinct_chamfers(),
        selected_colors=request.args.getlist('color'),
        selected_chamfers=request.args.getlist('chamfer'),
        sort_order=request.args.get('sort', 'default'),
    )


@bp.get('/price')
def price_list():
    repo = product_svc.repo
    return render_template('html/price.html',
        tiles=repo.get_by_category('tile'),
        borders=repo.get_by_category('border'),
    )


@bp.get('/info')
def info():
    return render_template('html/info.html')


@bp.get('/dashboard')
@login_required
def dashboard():
    cart   = cart_svc.get(current_user.id)
    orders = order_svc.get_user_orders(current_user.id)
    return render_template('html/dashboard.html', cart=cart, orders=orders)


@bp.get('/cart')
@login_required
def cart_page():
    cart = cart_svc.get(current_user.id)
    return render_template('html/cart.html', cart=cart)


@bp.get('/orders')
@login_required
def orders_page():
    orders = order_svc.get_user_orders(current_user.id)
    return render_template('html/orders.html', orders=orders)

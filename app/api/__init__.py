from flask import Blueprint, jsonify
from .v1.products import bp as products_bp
from .v1.users    import bp as users_bp
from .v1.cart     import bp as cart_bp
from .v1.orders   import bp as orders_bp

api_v1 = Blueprint('api_v1', __name__)

api_v1.register_blueprint(products_bp, url_prefix='/products')
api_v1.register_blueprint(users_bp,    url_prefix='/users')
api_v1.register_blueprint(cart_bp,     url_prefix='/cart')
api_v1.register_blueprint(orders_bp,   url_prefix='/orders')

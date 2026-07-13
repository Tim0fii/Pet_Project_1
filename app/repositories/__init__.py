from .base import BaseRepository
from app.models.user import User
from app.models.product import Product
from app.models.cart import Cart, CartItem
from app.models.order import Order
from app.models.payment import Payment
from app.extensions import db


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)

    def get_by_username(self, username):
        return User.query.filter_by(username=username).first()

    def get_by_email(self, email):
        return User.query.filter_by(email=email).first()


class ProductRepository(BaseRepository):
    def __init__(self):
        super().__init__(Product)

    def get_active(self):
        return Product.query.filter_by(is_active=True).all()

    def get_by_category(self, category):
        return Product.query.filter_by(category=category, is_active=True).all()

    def search(self, sort=None, colors=None, chamfers=None):
        q = Product.query.filter_by(is_active=True)
        if colors:
            q = q.filter(Product.color.in_(colors))
        if chamfers:
            q = q.filter(Product.chamfer.in_(chamfers))
        if sort == 'asc':
            q = q.order_by(Product.price.asc())
        elif sort == 'desc':
            q = q.order_by(Product.price.desc())
        return q.all()

    def distinct_colors(self):
        return [r[0] for r in db.session.query(Product.color).filter(
            Product.is_active==True, Product.color.isnot(None)).distinct().all()]

    def distinct_chamfers(self):
        return [r[0] for r in db.session.query(Product.chamfer).filter(
            Product.is_active==True, Product.chamfer.isnot(None)).distinct().all()]


class CartRepository(BaseRepository):
    def __init__(self):
        super().__init__(Cart)

    def get_by_user(self, user_id):
        return Cart.query.filter_by(user_id=user_id).first()

    def get_item(self, cart_id, product_id):
        return CartItem.query.filter_by(cart_id=cart_id, product_id=product_id).first()

    def add_item(self, cart, product_id, quantity=1):
        item = self.get_item(cart.id, product_id)
        if item:
            item.quantity += quantity
        else:
            item = CartItem(cart_id=cart.id, product_id=product_id, quantity=quantity)
            db.session.add(item)
        db.session.commit()
        return item

    def remove_item(self, item):
        db.session.delete(item)
        db.session.commit()

    def clear(self, cart):
        CartItem.query.filter_by(cart_id=cart.id).delete()
        db.session.commit()


class OrderRepository(BaseRepository):
    def __init__(self):
        super().__init__(Order)

    def get_by_user(self, user_id):
        return Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()

    def get_all_with_users(self):
        return Order.query.order_by(Order.created_at.desc()).all()


class PaymentRepository(BaseRepository):
    def __init__(self):
        super().__init__(Payment)

    def get_by_order(self, order_id):
        return Payment.query.filter_by(order_id=order_id).first()

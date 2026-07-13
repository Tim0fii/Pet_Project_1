import uuid
import random
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os

from app.models.user import User
from app.models.product import Product
from app.models.cart import Cart
from app.models.order import Order, OrderItem
from app.models.payment import Payment
from app.repositories import (
    UserRepository, ProductRepository,
    CartRepository, OrderRepository, PaymentRepository
)
from app.extensions import db


# ─── Auth Service ──────────────────────────────────────────────────────────────

class AuthService:
    def __init__(self):
        self.repo = UserRepository()

    def register(self, username, email, password):
        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or '@' not in email:
            errors.append('Invalid email address.')
        if len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if self.repo.get_by_username(username):
            errors.append('Username already taken.')
        if self.repo.get_by_email(email):
            errors.append('Email already registered.')
        if errors:
            return None, errors
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            role='user'
        )
        self.repo.save(user)
        return user, []

    def authenticate(self, username, password):
        user = self.repo.get_by_username(username)
        if user and check_password_hash(user.password, password):
            return user
        return None


# ─── Product Service ───────────────────────────────────────────────────────────

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

class ProductService:
    def __init__(self):
        self.repo = ProductRepository()

    def get_all(self, sort=None, colors=None, chamfers=None):
        return self.repo.search(sort, colors, chamfers)

    def get_by_id(self, id):
        p = self.repo.get_by_id(id)
        if not p or not p.is_active:
            return None
        return p

    def create(self, data, image_file=None, size_file=None, upload_folder=None):
        from flask import current_app
        if upload_folder is None:
            upload_folder = current_app.config.get('UPLOAD_FOLDER', os.path.join('static', 'Img'))
        name = str(data.get('name', '')).strip()
        if not name:
            return None, {'name': 'Name is required'}
        price, err = self._parse_price(data.get('price'))
        if err:
            return None, {'price': err}
        p = Product(
            name=name,
            category=data.get('category', 'tile'),
            price=price,
            color=data.get('color', ''),
            chamfer=data.get('chamfer', ''),
            shipping_norm=data.get('shipping_norm', ''),
            dimensions=data.get('dimensions', ''),
            stock=int(data.get('stock', 100)),
        )
        if image_file:
            p.image = self._save_file(image_file, upload_folder) or 'placeholder.jpg'
        if size_file:
            p.size_image = self._save_file(size_file, upload_folder) or 'none.jpg'
        self.repo.save(p)
        return p, None

    def update(self, id, data, image_file=None, size_file=None, upload_folder=None):
        from flask import current_app
        if upload_folder is None:
            upload_folder = current_app.config.get('UPLOAD_FOLDER', os.path.join('static', 'Img'))
        p = self.repo.get_by_id(id)
        if not p:
            return None, {'id': 'Product not found'}
        if 'name' in data:
            name = str(data['name']).strip()
            if not name:
                return None, {'name': 'Name cannot be empty'}
            p.name = name
        if 'price' in data:
            price, err = self._parse_price(data['price'])
            if err:
                return None, {'price': err}
            p.price = price
        for field in ('category', 'color', 'chamfer', 'shipping_norm', 'dimensions'):
            if field in data:
                setattr(p, field, str(data[field]).strip())
        if 'stock' in data:
            p.stock = int(data['stock'])
        if 'is_active' in data:
            p.is_active = bool(data['is_active'])
        if image_file:
            new = self._save_file(image_file, upload_folder)
            if new:
                p.image = new
        if size_file:
            new = self._save_file(size_file, upload_folder)
            if new:
                p.size_image = new
        self.repo.commit()
        return p, None

    def delete(self, id):
        p = self.repo.get_by_id(id)
        if not p:
            return False
        p.is_active = False   # soft delete
        self.repo.commit()
        return True

    def _parse_price(self, value):
        try:
            p = float(value)
            if p < 0:
                return None, 'Price must be non-negative'
            return p, None
        except (TypeError, ValueError):
            return None, 'Price must be a valid number'

    def _save_file(self, file, folder):
        if not file or not file.filename:
            return None
        ext = file.filename.rsplit('.', 1)[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return None
        filename = secure_filename(file.filename)
        os.makedirs(folder, exist_ok=True)
        file.save(os.path.join(folder, filename))
        return filename


# ─── Cart Service ──────────────────────────────────────────────────────────────

class CartService:
    def __init__(self):
        self.repo = CartRepository()
        self.product_repo = ProductRepository()

    def get_or_create(self, user_id):
        cart = self.repo.get_by_user(user_id)
        if not cart:
            cart = Cart(user_id=user_id)
            self.repo.save(cart)
        return cart

    def add_item(self, user_id, product_id, quantity=1):
        product = self.product_repo.get_by_id(product_id)
        if not product or not product.is_active:
            return None, 'Product not found'
        if quantity < 1:
            return None, 'Quantity must be at least 1'
        cart = self.get_or_create(user_id)
        self.repo.add_item(cart, product_id, quantity)
        return cart, None

    def remove_item(self, user_id, product_id):
        cart = self.repo.get_by_user(user_id)
        if not cart:
            return False
        item = self.repo.get_item(cart.id, product_id)
        if not item:
            return False
        self.repo.remove_item(item)
        return True

    def update_quantity(self, user_id, product_id, quantity):
        cart = self.repo.get_by_user(user_id)
        if not cart:
            return None, 'Cart not found'
        item = self.repo.get_item(cart.id, product_id)
        if not item:
            return None, 'Item not in cart'
        if quantity < 1:
            self.repo.remove_item(item)
        else:
            item.quantity = quantity
            self.repo.commit()
        return cart, None

    def clear(self, user_id):
        cart = self.repo.get_by_user(user_id)
        if cart:
            self.repo.clear(cart)

    def get(self, user_id):
        return self.repo.get_by_user(user_id)


# ─── Order Service ─────────────────────────────────────────────────────────────

class OrderService:
    def __init__(self):
        self.order_repo = OrderRepository()
        self.cart_repo  = CartRepository()

    def create_from_cart(self, user_id, delivery_address=None, contact_phone=None, notes=None):
        cart = self.cart_repo.get_by_user(user_id)
        if not cart or not cart.items:
            return None, 'Cart is empty'

        order = Order(
            user_id=user_id,
            status=Order.STATUS_PENDING,
            total=cart.total,
            delivery_address=delivery_address,
            contact_phone=contact_phone,
            notes=notes,
        )
        db.session.add(order)
        db.session.flush() 

        for item in cart.items:
            db.session.add(OrderItem(
                order_id=order.id,
                product_id=item.product_id,
                product_name=item.product.name,
                product_price=item.product.price,
                quantity=item.quantity,
            ))

        self.cart_repo.clear(cart)
        db.session.commit()
        return order, None

    def get_user_orders(self, user_id):
        return self.order_repo.get_by_user(user_id)

    def get_order(self, order_id, user_id=None):
        order = self.order_repo.get_by_id(order_id)
        if not order:
            return None
        if user_id and order.user_id != user_id:
            return None   # not owner
        return order

    def update_status(self, order_id, status):
        if status not in Order.STATUSES:
            return None, f'Invalid status. Must be one of: {Order.STATUSES}'
        order = self.order_repo.get_by_id(order_id)
        if not order:
            return None, 'Order not found'
        order.status = status
        self.order_repo.commit()
        return order, None

    def get_all(self):
        return self.order_repo.get_all_with_users()


# ─── Payment Service ───────────────────────────────────────────────────────────

class PaymentService:
    def __init__(self):
        self.repo = PaymentRepository()
        self.order_repo = OrderRepository()

    def process(self, order_id, method, user_id=None):
        """Simulated payment processing."""
        order = self.order_repo.get_by_id(order_id)
        if not order:
            return None, 'Order not found'
        if user_id and order.user_id != user_id:
            return None, 'Forbidden'
        if order.status not in (Order.STATUS_PENDING,):
            return None, f'Order cannot be paid (status: {order.status})'
        if order.payment and order.payment.status == Payment.STATUS_SUCCESS:
            return None, 'Order already paid'
        if method not in Payment.METHODS:
            return None, f'Invalid method. Must be one of: {Payment.METHODS}'

        if method == Payment.METHOD_CARD:
            success = random.random() > 0.1
        else:
            success = True

        payment = order.payment or Payment(order_id=order_id, amount=order.total, method=method)
        payment.method = method
        payment.transaction_id = f'TXN-{uuid.uuid4().hex[:12].upper()}'
        payment.status = Payment.STATUS_SUCCESS if success else Payment.STATUS_FAILED

        if success:
            order.status = Order.STATUS_PAID

        db.session.add(payment)
        db.session.commit()
        return payment, None

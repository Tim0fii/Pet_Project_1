from app.extensions import db


class Cart(db.Model):
    __tablename__ = 'carts'

    id      = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    user  = db.relationship('User', back_populates='cart')
    items = db.relationship('CartItem', back_populates='cart', cascade='all, delete-orphan')

    @property
    def total(self):
        return round(sum(i.subtotal for i in self.items), 2)

    @property
    def item_count(self):
        return sum(i.quantity for i in self.items)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'items': [i.to_dict() for i in self.items],
            'total': self.total,
            'item_count': self.item_count,
        }


class CartItem(db.Model):
    __tablename__ = 'cart_items'

    id         = db.Column(db.Integer, primary_key=True)
    cart_id    = db.Column(db.Integer, db.ForeignKey('carts.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity   = db.Column(db.Integer, nullable=False, default=1)

    cart    = db.relationship('Cart', back_populates='items')
    product = db.relationship('Product', back_populates='cart_items')

    @property
    def subtotal(self):
        return round(self.product.price * self.quantity, 2)

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product.name,
            'product_price': self.product.price,
            'quantity': self.quantity,
            'subtotal': self.subtotal,
        }

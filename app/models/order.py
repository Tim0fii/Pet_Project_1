from datetime import datetime
from app.extensions import db


class Order(db.Model):
    __tablename__ = 'orders'

    STATUS_PENDING   = 'pending'
    STATUS_PAID      = 'paid'
    STATUS_SHIPPED   = 'shipped'
    STATUS_DELIVERED = 'delivered'
    STATUS_CANCELLED = 'cancelled'
    STATUSES = [STATUS_PENDING, STATUS_PAID, STATUS_SHIPPED, STATUS_DELIVERED, STATUS_CANCELLED]

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status     = db.Column(db.String(20), nullable=False, default=STATUS_PENDING)
    total      = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Delivery info
    delivery_address = db.Column(db.String(300))
    contact_phone    = db.Column(db.String(30))
    notes            = db.Column(db.Text)

    user    = db.relationship('User', back_populates='orders')
    items   = db.relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
    payment = db.relationship('Payment', back_populates='order', uselist=False, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'status': self.status,
            'total': self.total,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'delivery_address': self.delivery_address,
            'contact_phone': self.contact_phone,
            'notes': self.notes,
            'items': [i.to_dict() for i in self.items],
            'payment': self.payment.to_dict() if self.payment else None,
        }


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id            = db.Column(db.Integer, primary_key=True)
    order_id      = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id    = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    product_name  = db.Column(db.String(150), nullable=False)   
    product_price = db.Column(db.Float, nullable=False)        
    quantity      = db.Column(db.Integer, nullable=False)

    order   = db.relationship('Order', back_populates='items')
    product = db.relationship('Product', back_populates='order_items')

    @property
    def subtotal(self):
        return round(self.product_price * self.quantity, 2)

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'product_price': self.product_price,
            'quantity': self.quantity,
            'subtotal': self.subtotal,
        }

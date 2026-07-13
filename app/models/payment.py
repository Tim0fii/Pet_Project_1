from datetime import datetime
from app.extensions import db


class Payment(db.Model):
    __tablename__ = 'payments'

    METHOD_CARD    = 'card'
    METHOD_CASH    = 'cash'
    METHOD_INVOICE = 'invoice'
    METHODS = [METHOD_CARD, METHOD_CASH, METHOD_INVOICE]

    STATUS_PENDING  = 'pending'
    STATUS_SUCCESS  = 'success'
    STATUS_FAILED   = 'failed'
    STATUS_REFUNDED = 'refunded'
    STATUSES = [STATUS_PENDING, STATUS_SUCCESS, STATUS_FAILED, STATUS_REFUNDED]

    id             = db.Column(db.Integer, primary_key=True)
    order_id       = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    amount         = db.Column(db.Float, nullable=False)
    method         = db.Column(db.String(20), nullable=False, default=METHOD_CARD)
    status         = db.Column(db.String(20), nullable=False, default=STATUS_PENDING)
    transaction_id = db.Column(db.String(100))   
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    order = db.relationship('Order', back_populates='payment')

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'amount': self.amount,
            'method': self.method,
            'status': self.status,
            'transaction_id': self.transaction_id,
            'created_at': self.created_at.isoformat(),
        }

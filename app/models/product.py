from app.extensions import db


class Product(db.Model):

    __tablename__ = 'products'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(150), nullable=False)
    category      = db.Column(db.String(50), nullable=False, default='tile')
    price         = db.Column(db.Float, nullable=False)
    color         = db.Column(db.String(50))
    chamfer       = db.Column(db.String(50))
    shipping_norm = db.Column(db.String(50))       
    dimensions    = db.Column(db.String(100))      
    weight        = db.Column(db.Float)            
    image         = db.Column(db.String(200), default='placeholder.jpg')
    size_image    = db.Column(db.String(200), default='none.jpg')
    stock         = db.Column(db.Integer, default=100)
    is_active     = db.Column(db.Boolean, default=True)

    cart_items  = db.relationship('CartItem', back_populates='product')
    order_items = db.relationship('OrderItem', back_populates='product')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'price': self.price,
            'color': self.color,
            'chamfer': self.chamfer,
            'shipping_norm': self.shipping_norm,
            'dimensions': self.dimensions,
            'weight': self.weight,
            'image': self.image,
            'size_image': self.size_image,
            'stock': self.stock,
            'is_active': self.is_active,
        }

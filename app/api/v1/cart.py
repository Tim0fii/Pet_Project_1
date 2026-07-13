from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.services import CartService

bp = Blueprint('cart', __name__)
svc = CartService()


@bp.get('')
@login_required
def get_cart():
    cart = svc.get(current_user.id)
    if not cart:
        return jsonify({'id': None, 'items': [], 'total': 0, 'item_count': 0})
    return jsonify(cart.to_dict())


@bp.post('/items')
@login_required
def add_item():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'JSON body required'}), 400
    product_id = data.get('product_id')
    quantity   = int(data.get('quantity', 1))
    if not product_id:
        return jsonify({'error': 'product_id is required'}), 422
    cart, err = svc.add_item(current_user.id, product_id, quantity)
    if err:
        return jsonify({'error': err}), 422
    return jsonify(cart.to_dict()), 201


@bp.put('/items/<int:product_id>')
@login_required
def update_item(product_id):
    data = request.get_json(silent=True)
    if not data or 'quantity' not in data:
        return jsonify({'error': 'quantity is required'}), 400
    cart, err = svc.update_quantity(current_user.id, product_id, int(data['quantity']))
    if err:
        return jsonify({'error': err}), 422
    return jsonify(cart.to_dict())


@bp.delete('/items/<int:product_id>')
@login_required
def remove_item(product_id):
    if not svc.remove_item(current_user.id, product_id):
        return jsonify({'error': 'Item not found in cart'}), 404
    return jsonify({'message': 'Item removed'})


@bp.delete('')
@login_required
def clear_cart():
    svc.clear(current_user.id)
    return jsonify({'message': 'Cart cleared'})

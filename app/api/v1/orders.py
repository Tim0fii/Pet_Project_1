from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.services import OrderService, PaymentService
from app.utils import admin_required

bp = Blueprint('orders', __name__)
svc     = OrderService()
pay_svc = PaymentService()


@bp.get('')
@login_required
def list_orders():
    if current_user.is_admin():
        orders = svc.get_all()
    else:
        orders = svc.get_user_orders(current_user.id)
    return jsonify([o.to_dict() for o in orders])


@bp.get('/<int:id>')
@login_required
def get_order(id):
    user_id = None if current_user.is_admin() else current_user.id
    order = svc.get_order(id, user_id)
    if not order:
        return jsonify({'error': 'Order not found'}), 404
    return jsonify(order.to_dict())


@bp.post('')
@login_required
def create_order():
    data = request.get_json(silent=True) or {}
    order, err = svc.create_from_cart(
        user_id=current_user.id,
        delivery_address=data.get('delivery_address'),
        contact_phone=data.get('contact_phone'),
        notes=data.get('notes'),
    )
    if err:
        return jsonify({'error': err}), 422
    return jsonify(order.to_dict()), 201


@bp.patch('/<int:id>/status')
@login_required
@admin_required
def update_status(id):
    data = request.get_json(silent=True)
    if not data or 'status' not in data:
        return jsonify({'error': 'status is required'}), 400
    order, err = svc.update_status(id, data['status'])
    if err:
        return jsonify({'error': err}), 422
    return jsonify(order.to_dict())


@bp.post('/<int:id>/pay')
@login_required
def pay_order(id):
    data = request.get_json(silent=True) or {}
    method = data.get('method', 'card')
    user_id = None if current_user.is_admin() else current_user.id
    payment, err = pay_svc.process(id, method, user_id)
    if err:
        return jsonify({'error': err}), 422
    return jsonify(payment.to_dict())

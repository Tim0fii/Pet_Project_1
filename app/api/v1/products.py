from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.services import ProductService
from app.utils import admin_required

bp = Blueprint('products', __name__)
svc = ProductService()


@bp.get('')
def list_products():
    products = svc.get_all(
        sort=request.args.get('sort'),
        colors=request.args.getlist('color'),
        chamfers=request.args.getlist('chamfer'),
    )
    return jsonify([p.to_dict() for p in products])


@bp.get('/<int:id>')
def get_product(id):
    p = svc.get_by_id(id)
    if not p:
        return jsonify({'error': 'Product not found'}), 404
    return jsonify(p.to_dict())


@bp.post('')
@login_required
@admin_required
def create_product():
    data = request.get_json(silent=True) or request.form.to_dict()
    p, err = svc.create(data, request.files.get('image_file'), request.files.get('size_file'))
    if err:
        return jsonify({'errors': err}), 422
    return jsonify(p.to_dict()), 201


@bp.put('/<int:id>')
@login_required
@admin_required
def update_product(id):
    data = request.get_json(silent=True) or request.form.to_dict()
    if not data:
        return jsonify({'error': 'Request body required'}), 400
    p, err = svc.update(id, data, request.files.get('image_file'), request.files.get('size_file'))
    if err:
        return jsonify({'errors': err}), 422
    return jsonify(p.to_dict())


@bp.delete('/<int:id>')
@login_required
@admin_required
def delete_product(id):
    if not svc.delete(id):
        return jsonify({'error': 'Product not found'}), 404
    return jsonify({'message': f'Product {id} deleted'}), 200

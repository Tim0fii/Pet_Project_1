from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from app.services import ProductService, OrderService
from app.repositories import UserRepository
from app.utils import admin_required

bp = Blueprint('admin_bp', __name__, url_prefix='/admin')
product_svc = ProductService()
order_svc   = OrderService()
user_repo   = UserRepository()


@bp.get('/')
@login_required
@admin_required
def index():
    return render_template('html/admin.html',
        products=product_svc.repo.get_all(),
        orders=order_svc.get_all(),
        users=user_repo.get_all(),
    )


@bp.post('/products/add')
@login_required
@admin_required
def add_product():
    data = request.form.to_dict()
    p, err = product_svc.create(
        data,
        request.files.get('image_file'),
        request.files.get('size_file'),
    )
    if err:
        for v in err.values():
            flash(v, 'danger')
    else:
        flash(f'Product "{p.name}" added.', 'success')
    return redirect(url_for('admin_bp.index'))


@bp.get('/products/<int:id>/edit')
@login_required
@admin_required
def edit_product(id):
    p = product_svc.get_by_id(id)
    if not p:
        flash('Product not found.', 'danger')
        return redirect(url_for('admin_bp.index'))
    return render_template('html/edit_product.html', product=p)


@bp.post('/products/<int:id>/edit')
@login_required
@admin_required
def edit_product_post(id):
    p, err = product_svc.update(
        id, request.form.to_dict(),
        request.files.get('image_file'),
        request.files.get('size_file'),
    )
    if err:
        for v in err.values():
            flash(v, 'danger')
    else:
        flash('Product updated.', 'success')
    return redirect(url_for('admin_bp.index'))


@bp.post('/products/<int:id>/delete')
@login_required
@admin_required
def delete_product(id):
    if product_svc.delete(id):
        flash('Product deleted.', 'success')
    else:
        flash('Product not found.', 'danger')
    return redirect(url_for('admin_bp.index'))


@bp.post('/orders/<int:id>/status')
@login_required
@admin_required
def update_order_status(id):
    status = request.form.get('status')
    _, err = order_svc.update_status(id, status)
    if err:
        flash(err, 'danger')
    else:
        flash('Order status updated.', 'success')
    return redirect(url_for('admin_bp.index'))

from functools import wraps
from flask import request, jsonify, redirect, url_for, flash
from flask_login import current_user


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated:
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Authentication required'}), 401
            return redirect(url_for('auth.login'))
        if not current_user.is_admin():
            if request.is_json or request.path.startswith('/api/'):
                return jsonify({'error': 'Forbidden: admin access required'}), 403
            flash('Access denied: admin only.', 'danger')
            return redirect(url_for('shop.index'))
        return f(*args, **kwargs)
    return decorated

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.services import AuthService

bp = Blueprint('auth', __name__)
svc = AuthService()


@bp.get('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))
    return render_template('html/login.html')


@bp.post('/login')
def login_post():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '')
    if not username or not password:
        flash('Please fill in all fields.', 'danger')
        return render_template('html/login.html')
    user = svc.authenticate(username, password)
    if user:
        login_user(user)
        return redirect(url_for('admin_bp.index') if user.is_admin() else url_for('shop.dashboard'))
    flash('Invalid username or password.', 'danger')
    return render_template('html/login.html')


@bp.get('/register')
def register():
    if current_user.is_authenticated:
        return redirect(url_for('shop.index'))
    return render_template('html/register.html')


@bp.post('/register')
def register_post():
    user, errors = svc.register(
        request.form.get('username', '').strip(),
        request.form.get('email', '').strip(),
        request.form.get('password', ''),
    )
    if request.form.get('password') != request.form.get('confirm_password'):
        errors.append('Passwords do not match.')
    if errors:
        for e in errors:
            flash(e, 'danger')
        return render_template('html/register.html')
    flash('Account created! Please log in.', 'success')
    return redirect(url_for('auth.login'))


@bp.get('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'success')
    return redirect(url_for('shop.index'))

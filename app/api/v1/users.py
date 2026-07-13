from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from app.repositories import UserRepository
from app.utils import admin_required

bp = Blueprint('users', __name__)
repo = UserRepository()


@bp.get('')
@login_required
@admin_required
def list_users():
    return jsonify([u.to_dict() for u in repo.get_all()])


@bp.get('/me')
@login_required
def me():
    return jsonify(current_user.to_dict())

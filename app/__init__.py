import os
from flask import Flask, jsonify, request
from dotenv import load_dotenv

load_dotenv()

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)


def create_app(config=None):
    app = Flask(
        __name__,
        template_folder=os.path.join(_ROOT, 'templates'),
        static_folder=os.path.join(_ROOT, 'static'),
        static_url_path='/static',
    )

    # ── Config ────────────────────────────────────────────────────────────────
    app.config['SECRET_KEY']                     = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
    app.config['SQLALCHEMY_DATABASE_URI']        = os.environ.get('DATABASE_URL', f'sqlite:///{os.path.join(_ROOT, "instance", "database.db")}')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['MAX_CONTENT_LENGTH']             = 5 * 1024 * 1024
    app.config['UPLOAD_FOLDER']                  = os.path.join(_ROOT, 'static', 'Img')

    if config:
        app.config.update(config)

    # ── Extensions ────────────────────────────────────────────────────────────
    from app.extensions import db, login_manager
    db.init_app(app)
    login_manager.init_app(app)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # ── Blueprints ────────────────────────────────────────────────────────────
    from app.controllers.auth  import bp as auth_bp
    from app.controllers.shop  import bp as shop_bp
    from app.controllers.admin import bp as admin_bp
    from app.api               import api_v1

    app.register_blueprint(auth_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_v1, url_prefix='/api/v1')

    # ── Health / Ready endpoints ───────────────────────────────────────────────
    @app.get('/health')
    def health():
        return jsonify({'status': 'ok', 'version': '2.0'})

    @app.get('/ready')
    def ready():
        try:
            db.session.execute(db.text('SELECT 1'))
            return jsonify({'status': 'ready', 'db': 'connected'})
        except Exception as e:
            return jsonify({'status': 'not ready', 'db': str(e)}), 503

    # ── JSON error handlers ───────────────────────────────────────────────────
    def _err(code, message):
        if request.is_json or request.path.startswith('/api/'):
            return jsonify({'error': message, 'code': code}), code
        from flask import render_template
        try:
            return render_template('html/error.html', code=code, message=message), code
        except Exception:
            return jsonify({'error': message, 'code': code}), code

    @app.errorhandler(400)
    def bad_request(e):        return _err(400, 'Bad request')

    @app.errorhandler(401)
    def unauthorized(e):       return _err(401, 'Authentication required')

    @app.errorhandler(403)
    def forbidden(e):          return _err(403, 'Forbidden')

    @app.errorhandler(404)
    def not_found(e):          return _err(404, 'Page not found')

    @app.errorhandler(405)
    def method_not_allowed(e): return _err(405, 'Method not allowed')

    @app.errorhandler(500)
    def server_error(e):       return _err(500, 'Internal server error')

    # ── DB init + seed ────────────────────────────────────────────────────────
    with app.app_context():
        os.makedirs(os.path.join(_ROOT, 'instance'), exist_ok=True)
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        db.create_all()
        _seed(db)

    return app


def _seed(db):
    from app.models.user import User
    from werkzeug.security import generate_password_hash
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(
            username='admin',
            email='admin@example.com',
            password=generate_password_hash(os.environ.get('ADMIN_PASSWORD', 'admin'), method='pbkdf2:sha256'),
            role='admin',
        ))
        db.session.commit()

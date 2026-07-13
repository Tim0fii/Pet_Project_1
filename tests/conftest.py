import pytest
from app import create_app
from app.extensions import db as _db
from app.models.user import User
from app.models.product import Product
from werkzeug.security import generate_password_hash


@pytest.fixture(scope='session')
def app():
    app = create_app({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SECRET_KEY': 'test-secret-key',
        'ADMIN_PASSWORD': 'AdminTest1!',
        'WTF_CSRF_ENABLED': False,
    })
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture(scope='function')
def db(app):
    with app.app_context():
        connection = _db.engine.connect()
        transaction = connection.begin()
        yield _db
        transaction.rollback()
        connection.close()


@pytest.fixture(scope='function')
def client(app, db):
    return app.test_client()


# ── Helper: create users ───────────────────────────────────────────────────────

def make_user(username='testuser', email='test@example.com', role='user', password='pass1234'):
    user = User(
        username=username,
        email=email,
        password=generate_password_hash(password, method='pbkdf2:sha256'),
        role=role,
    )
    _db.session.add(user)
    _db.session.commit()
    return user


def make_admin(username='admin', email='admin@example.com', password='adminpass'):
    return make_user(username, email, role='admin', password=password)


def make_product(name='Test Tile', price=150.0, category='tile', stock=50):
    p = Product(name=name, price=price, category=category,
                color='grey', chamfer='Chamfer', stock=stock)
    _db.session.add(p)
    _db.session.commit()
    return p


def login(client, username, password):
    return client.post('/login', data={'username': username, 'password': password},
                       follow_redirects=True)


def login_json(client, username, password):
    """Login and return client (session persists)."""
    client.post('/login', data={'username': username, 'password': password})
    return client

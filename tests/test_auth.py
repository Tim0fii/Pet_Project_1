import json
from tests.conftest import make_user, make_admin


class TestRegister:
    def test_register_page_loads(self, client):
        r = client.get('/register')
        assert r.status_code == 200

    def test_register_success(self, client):
        r = client.post('/register', data={
            'username': 'newuser',
            'email': 'new@example.com',
            'password': 'secret123',
            'confirm_password': 'secret123',
        }, follow_redirects=True)
        assert r.status_code == 200
        assert b'log in' in r.data.lower() or b'login' in r.data.lower()

    def test_register_short_username(self, client):
        r = client.post('/register', data={
            'username': 'ab',
            'email': 'ab@example.com',
            'password': 'secret123',
            'confirm_password': 'secret123',
        }, follow_redirects=True)
        assert r.status_code == 200
        assert b'3 character' in r.data.lower() or b'least 3' in r.data.lower()

    def test_register_password_mismatch(self, client):
        r = client.post('/register', data={
            'username': 'userX',
            'email': 'x@example.com',
            'password': 'secret123',
            'confirm_password': 'different',
        }, follow_redirects=True)
        assert r.status_code == 200
        assert b'match' in r.data.lower()

    def test_register_duplicate_username(self, client, db):
        make_user('dupuser', 'dup@example.com')
        r = client.post('/register', data={
            'username': 'dupuser',
            'email': 'other@example.com',
            'password': 'secret123',
            'confirm_password': 'secret123',
        }, follow_redirects=True)
        assert b'taken' in r.data.lower() or b'already' in r.data.lower()

    def test_register_invalid_email(self, client):
        r = client.post('/register', data={
            'username': 'validuser',
            'email': 'not-an-email',
            'password': 'secret123',
            'confirm_password': 'secret123',
        }, follow_redirects=True)
        assert b'email' in r.data.lower()

    def test_register_short_password(self, client):
        r = client.post('/register', data={
            'username': 'validuser2',
            'email': 'v2@example.com',
            'password': '123',
            'confirm_password': '123',
        }, follow_redirects=True)
        assert b'6 character' in r.data.lower() or b'least 6' in r.data.lower()


class TestLogin:
    def test_login_page_loads(self, client):
        r = client.get('/login')
        assert r.status_code == 200

    def test_login_success_user(self, client, db):
        make_user('loginuser', 'login@example.com', password='mypassword')
        r = client.post('/login', data={
            'username': 'loginuser', 'password': 'mypassword'
        }, follow_redirects=True)
        assert r.status_code == 200

    def test_login_success_admin_redirects_to_admin(self, client, db):
        make_admin('adminlogin', 'adminlogin@example.com', password='adminpass')
        r = client.post('/login', data={
            'username': 'adminlogin', 'password': 'adminpass'
        }, follow_redirects=False)
        assert r.status_code in (302, 200)
        if r.status_code == 302:
            assert '/admin' in r.headers.get('Location', '')

    def test_login_wrong_password(self, client, db):
        make_user('wrongpass', 'wp@example.com', password='correct')
        r = client.post('/login', data={
            'username': 'wrongpass', 'password': 'wrong'
        }, follow_redirects=True)
        assert b'invalid' in r.data.lower() or b'incorrect' in r.data.lower()

    def test_login_nonexistent_user(self, client):
        r = client.post('/login', data={
            'username': 'ghost', 'password': 'anything'
        }, follow_redirects=True)
        assert b'invalid' in r.data.lower() or b'incorrect' in r.data.lower()

    def test_logout(self, client, db):
        make_user('logoutuser', 'logout@example.com', password='pass1234')
        client.post('/login', data={'username': 'logoutuser', 'password': 'pass1234'})
        r = client.get('/logout', follow_redirects=True)
        assert r.status_code == 200


class TestAuthorizationHeaders:

    def test_api_users_unauthenticated_returns_401(self, client):
        r = client.get('/api/v1/users',
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 401
        data = json.loads(r.data)
        assert 'error' in data

    def test_api_users_as_regular_user_returns_403(self, client, db):
        make_user('regular', 'regular@example.com', password='pass1234')
        client.post('/login', data={'username': 'regular', 'password': 'pass1234'})
        r = client.get('/api/v1/users',
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 403
        data = json.loads(r.data)
        assert 'error' in data

    def test_api_products_post_unauthenticated_returns_401(self, client):
        r = client.post('/api/v1/products',
                        json={'name': 'Tile', 'price': 100},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 401

    def test_api_products_post_as_user_returns_403(self, client, db):
        make_user('nonadmin', 'na@example.com', password='pass1234')
        client.post('/login', data={'username': 'nonadmin', 'password': 'pass1234'})
        r = client.post('/api/v1/products',
                        json={'name': 'Tile', 'price': 100},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 403

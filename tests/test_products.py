import json
from tests.conftest import make_user, make_admin, make_product


class TestProductsPublic:
    def test_list_products_public(self, client):
        r = client.get('/api/v1/products')
        assert r.status_code == 200
        assert isinstance(json.loads(r.data), list)

    def test_list_products_returns_only_active(self, client, db):
        make_product('Active Tile', price=100.0)
        r = client.get('/api/v1/products')
        data = json.loads(r.data)
        assert all(p['is_active'] for p in data)

    def test_get_product_by_id(self, client, db):
        p = make_product('Single Tile', price=200.0)
        r = client.get(f'/api/v1/products/{p.id}')
        assert r.status_code == 200
        data = json.loads(r.data)
        assert data['name'] == 'Single Tile'
        assert data['price'] == 200.0

    def test_get_nonexistent_product_returns_404(self, client):
        r = client.get('/api/v1/products/99999')
        assert r.status_code == 404
        data = json.loads(r.data)
        assert 'error' in data

    def test_product_response_has_required_fields(self, client, db):
        make_product('Field Test')
        r = client.get('/api/v1/products')
        items = json.loads(r.data)
        if items:
            for field in ('id', 'name', 'price', 'category', 'is_active'):
                assert field in items[0], f'Missing field: {field}'

    def test_filter_by_sort_asc(self, client, db):
        make_product('Cheap', price=50.0)
        make_product('Expensive', price=500.0)
        r = client.get('/api/v1/products?sort=asc')
        items = json.loads(r.data)
        prices = [i['price'] for i in items]
        assert prices == sorted(prices)


class TestProductsAdminCreate:
    def test_create_product_as_admin(self, client, db):
        make_admin('adm', 'adm@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm', 'password': 'adminpass'})
        r = client.post('/api/v1/products',
                        json={'name': 'New Tile', 'price': 350.0, 'category': 'tile'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 201
        data = json.loads(r.data)
        assert data['name'] == 'New Tile'
        assert data['price'] == 350.0

    def test_create_product_missing_name_returns_422(self, client, db):
        make_admin('adm2', 'adm2@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm2', 'password': 'adminpass'})
        r = client.post('/api/v1/products',
                        json={'price': 100.0},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422
        data = json.loads(r.data)
        assert 'errors' in data

    def test_create_product_negative_price_returns_422(self, client, db):
        make_admin('adm3', 'adm3@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm3', 'password': 'adminpass'})
        r = client.post('/api/v1/products',
                        json={'name': 'Bad Tile', 'price': -50},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422

    def test_create_product_invalid_price_returns_422(self, client, db):
        make_admin('adm4', 'adm4@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm4', 'password': 'adminpass'})
        r = client.post('/api/v1/products',
                        json={'name': 'Bad Tile', 'price': 'not_a_number'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422


class TestProductsAdminUpdate:
    def test_update_product(self, client, db):
        p = make_product('Old Name', price=100.0)
        make_admin('adm5', 'adm5@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm5', 'password': 'adminpass'})
        r = client.put(f'/api/v1/products/{p.id}',
                       json={'name': 'New Name', 'price': 999.0},
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 200
        data = json.loads(r.data)
        assert data['name'] == 'New Name'
        assert data['price'] == 999.0

    def test_update_nonexistent_returns_404(self, client, db):
        make_admin('adm6', 'adm6@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm6', 'password': 'adminpass'})
        r = client.put('/api/v1/products/99999',
                       json={'name': 'Ghost'},
                       headers={'Content-Type': 'application/json'})
        assert r.status_code in (404, 422)


class TestProductsAdminDelete:
    def test_delete_product_soft(self, client, db):
        p = make_product('To Delete', price=100.0)
        make_admin('adm7', 'adm7@example.com', password='adminpass')
        client.post('/login', data={'username': 'adm7', 'password': 'adminpass'})
        r = client.delete(f'/api/v1/products/{p.id}',
                          headers={'Content-Type': 'application/json'})
        assert r.status_code == 200
        r2 = client.get(f'/api/v1/products/{p.id}')
        assert r2.status_code == 404

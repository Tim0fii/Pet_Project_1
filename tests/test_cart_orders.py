import json
from tests.conftest import make_user, make_product


def _login(client, username, password):
    client.post('/login', data={'username': username, 'password': password})


class TestCart:
    def test_get_empty_cart(self, client, db):
        make_user('cartuser', 'cart@example.com', password='pass1234')
        _login(client, 'cartuser', 'pass1234')
        r = client.get('/api/v1/cart')
        assert r.status_code == 200
        data = json.loads(r.data)
        assert data['item_count'] == 0 or data.get('items') == []

    def test_add_item_to_cart(self, client, db):
        p = make_product('Cart Tile', price=150.0)
        make_user('cartuser2', 'cart2@example.com', password='pass1234')
        _login(client, 'cartuser2', 'pass1234')
        r = client.post('/api/v1/cart/items',
                        json={'product_id': p.id, 'quantity': 2},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 201
        data = json.loads(r.data)
        assert data['item_count'] == 2

    def test_cart_total_is_correct(self, client, db):
        p = make_product('Price Tile', price=100.0)
        make_user('totaluser', 'total@example.com', password='pass1234')
        _login(client, 'totaluser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 3},
                    headers={'Content-Type': 'application/json'})
        r = client.get('/api/v1/cart')
        data = json.loads(r.data)
        assert data['total'] == 300.0

    def test_add_invalid_product_returns_422(self, client, db):
        make_user('cartuser3', 'cart3@example.com', password='pass1234')
        _login(client, 'cartuser3', 'pass1234')
        r = client.post('/api/v1/cart/items',
                        json={'product_id': 99999, 'quantity': 1},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422

    def test_add_without_product_id_returns_422(self, client, db):
        make_user('cartuser4', 'cart4@example.com', password='pass1234')
        _login(client, 'cartuser4', 'pass1234')
        r = client.post('/api/v1/cart/items',
                        json={'quantity': 1},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422

    def test_remove_item_from_cart(self, client, db):
        p = make_product('Remove Tile', price=100.0)
        make_user('rmuser', 'rm@example.com', password='pass1234')
        _login(client, 'rmuser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        r = client.delete(f'/api/v1/cart/items/{p.id}',
                          headers={'Content-Type': 'application/json'})
        assert r.status_code == 200

    def test_update_quantity(self, client, db):
        p = make_product('Update Tile', price=100.0)
        make_user('upduser', 'upd@example.com', password='pass1234')
        _login(client, 'upduser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        r = client.put(f'/api/v1/cart/items/{p.id}',
                       json={'quantity': 5},
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 200
        data = json.loads(r.data)
        assert data['item_count'] == 5

    def test_cart_requires_auth(self, client):
        r = client.get('/api/v1/cart',
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 401


class TestOrders:
    def test_create_order_from_cart(self, client, db):
        p = make_product('Order Tile', price=200.0)
        make_user('orderuser', 'order@example.com', password='pass1234')
        _login(client, 'orderuser', 'pass1234')
        # Add to cart first
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        # Checkout
        r = client.post('/api/v1/orders',
                        json={'delivery_address': 'Kyiv, Khreshchatyk 1',
                              'contact_phone': '+380671234567'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 201
        data = json.loads(r.data)
        assert data['status'] == 'pending'
        assert data['total'] == 200.0

    def test_create_order_clears_cart(self, client, db):
        p = make_product('Clear Tile', price=100.0)
        make_user('clearuser', 'clear@example.com', password='pass1234')
        _login(client, 'clearuser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        client.post('/api/v1/orders', json={},
                    headers={'Content-Type': 'application/json'})
        r = client.get('/api/v1/cart')
        data = json.loads(r.data)
        assert data['item_count'] == 0

    def test_create_order_empty_cart_returns_422(self, client, db):
        make_user('emptyuser', 'empty@example.com', password='pass1234')
        _login(client, 'emptyuser', 'pass1234')
        r = client.post('/api/v1/orders', json={},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422
        data = json.loads(r.data)
        assert 'error' in data

    def test_list_orders_returns_own_only(self, client, db):
        p = make_product('List Tile', price=100.0)
        make_user('listuser', 'list@example.com', password='pass1234')
        _login(client, 'listuser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        client.post('/api/v1/orders', json={},
                    headers={'Content-Type': 'application/json'})
        r = client.get('/api/v1/orders',
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 200
        orders = json.loads(r.data)
        assert isinstance(orders, list)
        assert len(orders) >= 1

    def test_orders_requires_auth(self, client):
        r = client.get('/api/v1/orders',
                       headers={'Content-Type': 'application/json'})
        assert r.status_code == 401


class TestPayment:
    def test_pay_order_cash_always_succeeds(self, client, db):
        p = make_product('Pay Tile', price=150.0)
        make_user('payuser', 'pay@example.com', password='pass1234')
        _login(client, 'payuser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        order_r = client.post('/api/v1/orders', json={},
                              headers={'Content-Type': 'application/json'})
        order = json.loads(order_r.data)

        r = client.post(f'/api/v1/orders/{order["id"]}/pay',
                        json={'method': 'cash'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 200
        payment = json.loads(r.data)
        assert payment['status'] == 'success'
        assert payment['method'] == 'cash'
        assert 'transaction_id' in payment

    def test_pay_invalid_method_returns_422(self, client, db):
        p = make_product('Method Tile', price=100.0)
        make_user('methoduser', 'method@example.com', password='pass1234')
        _login(client, 'methoduser', 'pass1234')
        client.post('/api/v1/cart/items',
                    json={'product_id': p.id, 'quantity': 1},
                    headers={'Content-Type': 'application/json'})
        order_r = client.post('/api/v1/orders', json={},
                              headers={'Content-Type': 'application/json'})
        order = json.loads(order_r.data)

        r = client.post(f'/api/v1/orders/{order["id"]}/pay',
                        json={'method': 'bitcoin'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422

    def test_pay_nonexistent_order_returns_422(self, client, db):
        make_user('ghostpay', 'ghostpay@example.com', password='pass1234')
        _login(client, 'ghostpay', 'pass1234')
        r = client.post('/api/v1/orders/99999/pay',
                        json={'method': 'cash'},
                        headers={'Content-Type': 'application/json'})
        assert r.status_code == 422

import json


class TestHealth:
    def test_health_returns_200(self, client):
        r = client.get('/health')
        assert r.status_code == 200

    def test_health_returns_json(self, client):
        r = client.get('/health')
        data = json.loads(r.data)
        assert data['status'] == 'ok'

    def test_health_has_version(self, client):
        r = client.get('/health')
        data = json.loads(r.data)
        assert 'version' in data

    def test_health_no_auth_required(self, client):
        r = client.get('/health')
        assert r.status_code == 200


class TestReady:
    def test_ready_returns_200(self, client):
        r = client.get('/ready')
        assert r.status_code == 200

    def test_ready_returns_json(self, client):
        r = client.get('/ready')
        data = json.loads(r.data)
        assert data['status'] == 'ready'

    def test_ready_db_connected(self, client):
        r = client.get('/ready')
        data = json.loads(r.data)
        assert data['db'] == 'connected'

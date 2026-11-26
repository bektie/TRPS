import pytest
from fastapi.testclient import TestClient
from gatelog.config import Settings
from gatelog.app import create_app
@pytest.fixture(scope='session')
def settings():
    return Settings(_env_file=None,database_url='postgresql://demo:demo@localhost/gate',jwt_secret='a'*40,admin_password='admin-test-pass',operator_password='operator-test-pass',reporter_password='reporter-test-pass',broker_url='amqp://localhost',cache_url='redis://localhost')
@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as c: yield c
@pytest.fixture
def headers(client):
    r=client.post('/v1/auth/login',json={'username':'admin','password':'admin-test-pass'})
    return {'Authorization':'Bearer '+r.json()['access_token']}

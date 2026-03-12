from tests.conftest import auth_header


def test_register_and_login_flow(client):
    register_payload = {
        'username': 'new_customer',
        'email': 'new_customer@example.com',
        'phone': '13800009999',
        'password': 'NewPass123!',
    }
    register_resp = client.post('/api/auth/register', json=register_payload)
    assert register_resp.status_code == 200
    assert register_resp.json()['code'] == 0

    login_resp = client.post('/api/auth/login', json={'username': 'new_customer', 'password': 'NewPass123!'})
    assert login_resp.status_code == 200
    assert login_resp.json()['code'] == 0
    assert login_resp.json()['data']['token_type'] == 'bearer'


def test_login_invalid_password(client):
    response = client.post('/api/auth/login', json={'username': 'admin', 'password': 'wrong123'})
    assert response.status_code == 400
    assert response.json()['code'] == 4010


def test_change_password_success(client, customer_token):
    change_resp = client.post(
        '/api/auth/change-password',
        json={'old_password': 'Customer123!', 'new_password': 'Customer456!'},
        headers=auth_header(customer_token),
    )
    assert change_resp.status_code == 200
    assert change_resp.json()['data']['changed'] is True

    relogin_resp = client.post('/api/auth/login', json={'username': 'customer01', 'password': 'Customer456!'})
    assert relogin_resp.status_code == 200
    assert relogin_resp.json()['code'] == 0


def test_me_endpoint(client, customer_token):
    response = client.get('/api/users/me', headers=auth_header(customer_token))
    assert response.status_code == 200
    data = response.json()['data']
    assert data['username'] == 'customer01'
    assert data['role'] == 'customer'


def test_admin_list_users(client, admin_token):
    response = client.get('/api/users', headers=auth_header(admin_token))
    assert response.status_code == 200
    assert response.json()['code'] == 0
    assert response.json()['data']['total'] >= 4


def test_non_admin_list_users_forbidden(client, customer_token):
    response = client.get('/api/users', headers=auth_header(customer_token))
    assert response.status_code == 400
    assert response.json()['code'] == 4030

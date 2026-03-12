from tests.conftest import auth_header


def create_customer_device(client, token, sn='SN-DEV-001') -> int:
    payload = {
        'device_sn': sn,
        'device_name': 'Washer',
        'model': 'W-100',
        'online_status': 'online',
        'device_status': 'active',
    }
    response = client.post('/api/devices', json=payload, headers=auth_header(token))
    assert response.status_code == 200
    return response.json()['data']['id']


def test_customer_create_device(client, customer_token):
    device_id = create_customer_device(client, customer_token)
    detail = client.get(f'/api/devices/{device_id}', headers=auth_header(customer_token))
    assert detail.status_code == 200
    assert detail.json()['data']['device_name'] == 'Washer'


def test_customer_list_only_own_devices(client, customer_token, admin_token):
    create_customer_device(client, customer_token, sn='SN-DEV-CUST-001')
    create_customer_device(client, customer_token, sn='SN-DEV-CUST-002')

    list_customer = client.get('/api/devices', headers=auth_header(customer_token))
    assert list_customer.status_code == 200
    assert list_customer.json()['data']['total'] >= 2

    admin_create_payload = {
        'device_sn': 'SN-DEV-ADMIN-001',
        'device_name': 'AC',
        'model': 'A-88',
        'owner_user_id': 1,
        'online_status': 'offline',
        'device_status': 'maintenance',
    }
    admin_create = client.post('/api/devices', json=admin_create_payload, headers=auth_header(admin_token))
    assert admin_create.status_code == 200

    list_customer_again = client.get('/api/devices', headers=auth_header(customer_token))
    assert list_customer_again.status_code == 200
    items = list_customer_again.json()['data']['items']
    assert all(item['owner_user_id'] != 1 for item in items)


def test_admin_bind_owner(client, admin_token, customer_token):
    device_id = create_customer_device(client, customer_token, sn='SN-DEV-BIND-001')
    bind_resp = client.patch(f'/api/devices/{device_id}/bind?owner_user_id=1', headers=auth_header(admin_token))
    assert bind_resp.status_code == 200
    assert bind_resp.json()['data']['owner_user_id'] == 1


def test_customer_cannot_rebind_owner(client, customer_token):
    device_id = create_customer_device(client, customer_token, sn='SN-DEV-BIND-002')
    bind_resp = client.patch(f'/api/devices/{device_id}/bind?owner_user_id=1', headers=auth_header(customer_token))
    assert bind_resp.status_code == 400
    assert bind_resp.json()['code'] == 4030


def test_device_filter_params(client, customer_token):
    create_customer_device(client, customer_token, sn='SN-DEV-FILTER-001')
    response = client.get('/api/devices?keyword=FILTER&page=1&page_size=10', headers=auth_header(customer_token))
    assert response.status_code == 200
    assert response.json()['code'] == 0
    assert response.json()['data']['total'] >= 1

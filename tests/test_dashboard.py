from tests.conftest import auth_header


def test_dashboard_requires_permission(client, customer_token):
    response = client.get('/api/dashboard/overview', headers=auth_header(customer_token))
    assert response.status_code == 400


def test_dashboard_overview_admin(client, admin_token):
    response = client.get('/api/dashboard/overview', headers=auth_header(admin_token))
    assert response.status_code == 200
    assert response.json()['code'] == 0


def test_dashboard_ticket_time_metric(client, admin_token):
    response = client.get('/api/dashboard/ticket-time', headers=auth_header(admin_token))
    assert response.status_code == 200
    data = response.json()['data']
    assert 'avg_accept_hours' in data
    assert 'avg_finish_hours' in data

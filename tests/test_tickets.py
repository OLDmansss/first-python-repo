from tests.conftest import auth_header


def create_customer_device(client, customer_token, sn='SN-TICKET-DEV-001'):
    payload = {
        'device_sn': sn,
        'device_name': 'Router',
        'model': 'R-1',
        'online_status': 'online',
        'device_status': 'active',
    }
    response = client.post('/api/devices', json=payload, headers=auth_header(customer_token))
    assert response.status_code == 200
    return response.json()['data']['id']


def create_ticket(client, customer_token, device_id):
    payload = {
        'title': 'Network down',
        'description': 'Internet is disconnected for 2 hours.',
        'ticket_type': 'repair',
        'priority': 'urgent',
        'device_id': device_id,
    }
    response = client.post('/api/tickets', json=payload, headers=auth_header(customer_token))
    assert response.status_code == 200
    return response.json()['data']['id']


def test_ticket_full_workflow(client, customer_token, service_token, engineer_token):
    device_id = create_customer_device(client, customer_token)
    ticket_id = create_ticket(client, customer_token, device_id)

    accept_resp = client.post(f'/api/tickets/{ticket_id}/accept', json={'content': 'accepted by csr'}, headers=auth_header(service_token))
    assert accept_resp.status_code == 200
    assert accept_resp.json()['data']['status'] == 'pending_assign'

    assign_resp = client.post(f'/api/tickets/{ticket_id}/assign', json={'engineer_id': 3, 'content': 'assign to engineer01'}, headers=auth_header(service_token))
    assert assign_resp.status_code == 200
    assert assign_resp.json()['data']['status'] == 'processing'

    take_resp = client.post(f'/api/tickets/{ticket_id}/take', json={'content': 'on the way'}, headers=auth_header(engineer_token))
    assert take_resp.status_code == 200

    record_resp = client.post(f'/api/tickets/{ticket_id}/records', json={'content': 'checked device power module'}, headers=auth_header(engineer_token))
    assert record_resp.status_code == 200

    finish_resp = client.post(f'/api/tickets/{ticket_id}/finish', json={'content': 'issue fixed'}, headers=auth_header(engineer_token))
    assert finish_resp.status_code == 200
    assert finish_resp.json()['data']['status'] == 'pending_confirm'

    confirm_resp = client.post(f'/api/tickets/{ticket_id}/confirm', json={'content': 'confirmed by customer'}, headers=auth_header(customer_token))
    assert confirm_resp.status_code == 200
    assert confirm_resp.json()['data']['status'] == 'completed'

    comment_resp = client.post(f'/api/tickets/{ticket_id}/comment', json={'score': 5, 'content': 'resolved quickly', 'is_resolved': True}, headers=auth_header(customer_token))
    assert comment_resp.status_code == 200


def test_ticket_reopen_flow(client, customer_token, service_token, engineer_token):
    device_id = create_customer_device(client, customer_token, 'SN-TICKET-DEV-REOPEN-001')
    ticket_id = create_ticket(client, customer_token, device_id)

    client.post(f'/api/tickets/{ticket_id}/accept', json={'content': 'accepted'}, headers=auth_header(service_token))
    client.post(f'/api/tickets/{ticket_id}/assign', json={'engineer_id': 3, 'content': 'assign'}, headers=auth_header(service_token))
    client.post(f'/api/tickets/{ticket_id}/take', json={'content': 'take'}, headers=auth_header(engineer_token))
    client.post(f'/api/tickets/{ticket_id}/finish', json={'content': 'finish'}, headers=auth_header(engineer_token))

    reopen_resp = client.post(f'/api/tickets/{ticket_id}/reopen', json={'content': 'problem persists'}, headers=auth_header(customer_token))
    assert reopen_resp.status_code == 200
    assert reopen_resp.json()['data']['status'] == 'processing'


def test_ticket_records_and_attachments(client, customer_token, service_token, engineer_token):
    device_id = create_customer_device(client, customer_token, 'SN-TICKET-DEV-ATTACH-001')
    ticket_id = create_ticket(client, customer_token, device_id)

    client.post(f'/api/tickets/{ticket_id}/accept', json={'content': 'accepted'}, headers=auth_header(service_token))
    client.post(f'/api/tickets/{ticket_id}/assign', json={'engineer_id': 3, 'content': 'assign'}, headers=auth_header(service_token))

    records_resp = client.get(f'/api/tickets/{ticket_id}/records', headers=auth_header(engineer_token))
    assert records_resp.status_code == 200
    assert len(records_resp.json()['data']) >= 3

    upload_resp = client.post(
        f'/api/tickets/{ticket_id}/attachments',
        headers=auth_header(customer_token),
        files={'file': ('image.png', b'png-bytes', 'image/png')},
    )
    assert upload_resp.status_code == 200

    attachments_resp = client.get(f'/api/tickets/{ticket_id}/attachments', headers=auth_header(customer_token))
    assert attachments_resp.status_code == 200
    assert len(attachments_resp.json()['data']) >= 1


def test_ticket_cancel_path(client, customer_token):
    device_id = create_customer_device(client, customer_token, 'SN-TICKET-DEV-CANCEL-001')
    ticket_id = create_ticket(client, customer_token, device_id)

    cancel_resp = client.post(f'/api/tickets/{ticket_id}/cancel', json={'content': 'no longer needed'}, headers=auth_header(customer_token))
    assert cancel_resp.status_code == 200
    assert cancel_resp.json()['data']['status'] == 'cancelled'


def test_ticket_search(client, customer_token):
    device_id = create_customer_device(client, customer_token, 'SN-TICKET-DEV-SEARCH-001')
    create_ticket(client, customer_token, device_id)

    response = client.get('/api/tickets?keyword=Network&page=1&page_size=10', headers=auth_header(customer_token))
    assert response.status_code == 200
    assert response.json()['data']['total'] >= 1

from pymongo import MongoClient


def test_health_reports_mongodb_mode(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok', 'database_mode': 'mongodb'}


def test_home_redirects_to_events_ui(client):
    response = client.get('/', follow_redirects=False)
    assert response.status_code == 303
    assert response.headers['location'] == '/ui/events'


def test_empty_event_list(client):
    response = client.get('/api/events')
    assert response.status_code == 200
    assert response.json() == []


def test_create_event_persists_in_real_mongodb(client):
    payload = {'title':'Проверка MongoDB', 'location':'Уфа', 'description':'Сохранённый документ', 'tags':['mongo','fastapi']}
    response = client.post('/api/events', json=payload)
    assert response.status_code == 201
    item = response.json()
    assert item['title'] == payload['title']
    db = MongoClient('mongodb://127.0.0.1:27017')['planner_test']
    stored = db['events'].find_one({'title':payload['title']})
    assert stored is not None and str(stored['_id']) == item['id']
    assert payload['title'] in client.get('/db-view').text


def test_read_event_by_id(client):
    item = client.post('/api/events', json={'title':'Чтение события','location':'Самара'}).json()
    response = client.get(f"/api/events/{item['id']}")
    assert response.status_code == 200
    assert response.json()['id'] == item['id']


def test_update_event(client):
    item = client.post('/api/events', json={'title':'Старое название'}).json()
    response = client.patch(f"/api/events/{item['id']}", json={'title':'Новое название'})
    assert response.status_code == 200
    assert response.json()['title'] == 'Новое название'


def test_delete_event(client):
    item = client.post('/api/events', json={'title':'Удаляемое событие'}).json()
    response = client.delete(f"/api/events/{item['id']}")
    assert response.status_code == 204
    assert client.get(f"/api/events/{item['id']}").status_code == 404


def test_unknown_event_returns_404(client):
    assert client.get('/api/events/000000000000000000000001').status_code == 404


def test_invalid_event_payload_returns_422(client):
    assert client.post('/api/events', json={'title':'x'}).status_code == 422


def test_openapi_exposes_crud_routes(client):
    paths = client.get('/openapi.json').json()['paths']
    assert '/api/events' in paths
    assert '/api/events/{event_id}' in paths
    assert {'get','post'} <= set(paths['/api/events'].keys())


def test_ui_create_edit_delete_lifecycle(client):
    created = client.post('/ui/events', data={'title':'UI-событие','location':'Уфа','description':'Проверка Jinja2'}, follow_redirects=False)
    assert created.status_code == 303
    listing = client.get('/ui/events')
    assert listing.status_code == 200 and 'UI-событие' in listing.text
    item = client.get('/api/events').json()[0]
    detail = client.get(f"/ui/events/{item['id']}")
    assert detail.status_code == 200 and 'Редактирование события' in detail.text
    updated = client.post(f"/ui/events/{item['id']}/edit", data={'title':'UI-событие изменено','location':'Уфа','description':'Обновлено'}, follow_redirects=False)
    assert updated.status_code == 303
    assert 'UI-событие изменено' in client.get('/ui/events').text
    deleted = client.post(f"/ui/events/{item['id']}/delete", follow_redirects=False)
    assert deleted.status_code == 303
    assert client.get('/api/events').json() == []

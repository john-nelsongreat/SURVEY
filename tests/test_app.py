from app import create_app


def test_home_route():
    app = create_app(testing=True)
    client = app.test_client()

    response = client.get('/')

    assert response.status_code == 200
    assert b'Survey platform foundation running' in response.data

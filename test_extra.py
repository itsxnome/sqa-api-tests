import requests

BASE_URL = "https://jsonplaceholder.typicode.com"


def test_extra_get_post_1():
    r = requests.get(f"{BASE_URL}/posts/1", timeout=10)
    assert r.status_code == 200
    assert r.json()["id"] == 1


def test_extra_create_post():
    body = {"title": "lab14", "body": "added from CI lab", "userId": 1}
    r = requests.post(f"{BASE_URL}/posts", json=body, timeout=10)
    assert r.status_code == 201
    assert r.json()["title"] == "lab14"

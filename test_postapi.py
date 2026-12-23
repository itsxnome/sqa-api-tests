import os
import time

import pytest
import requests

BASE_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
MAX_SECONDS = 2.0


@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        r = requests.request(method, BASE_URL + path, timeout=10, **kwargs)
        return r, time.perf_counter() - start
    return _call


def test_create_post(call):
    body = {"title": "API testing lab", "body": "Created by pytest for Lab 11", "userId": 7}
    r, secs = call("POST", "/posts", json=body)
    assert r.status_code == 201
    assert secs < MAX_SECONDS
    data = r.json()
    assert data["title"] == body["title"]
    assert data["body"] == body["body"]
    assert data["userId"] == body["userId"]
    assert "id" in data

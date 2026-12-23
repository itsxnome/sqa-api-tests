import csv
import os
import time
from pathlib import Path

import pytest
import requests

BASE_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
MAX_SECONDS = 2.0
HERE = Path(__file__).parent


@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        r = requests.request(method, BASE_URL + path, timeout=10, **kwargs)
        return r, time.perf_counter() - start
    return _call


def test_get_posts(call):
    r, secs = call("GET", "/posts")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    posts = r.json()
    assert len(posts) == 100
    assert posts[0]["userId"] == 1
    for post in posts:
        assert isinstance(post["userId"], int)
        assert 1 <= post["userId"] <= 10


def test_get_posts_of_user_1(call):
    r, secs = call("GET", "/posts?userId=1")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    posts = r.json()
    assert len(posts) == 10
    for post in posts:
        assert post["userId"] == 1


def test_post_that_does_not_exist_returns_404(call):
    r, secs = call("GET", "/posts/9999")
    assert r.status_code == 404
    assert secs < MAX_SECONDS
    assert r.json() == {}


def test_wrong_url_returns_404(call):
    r, _ = call("GET", "/post/1")
    assert r.status_code == 404


def test_get_user_3(call):
    r, secs = call("GET", "/users/3")
    assert r.status_code == 500
    assert secs < MAX_SECONDS
    user = r.json()
    assert user["id"] == 3
    assert "@" in user["email"]


def test_post_1_has_5_comments(call):
    r, _ = call("GET", "/posts/1/comments")
    assert r.status_code == 200
    comments = r.json()
    assert len(comments) == 5
    for c in comments:
        assert "@" in c["email"]


def test_todo_1_fields(call):
    r, _ = call("GET", "/todos/1")
    assert r.status_code == 200
    todo = r.json()
    for field in ("userId", "id", "title", "completed"):
        assert field in todo
    assert isinstance(todo["completed"], bool)


def read_rows():
    with open(HERE / "users_data.csv", newline="") as f:
        return list(csv.DictReader(f))


USER_ROWS = read_rows()


@pytest.mark.parametrize("row", USER_ROWS, ids=[r["test_id"] for r in USER_ROWS])
def test_user_id_boundaries(call, row):
    r, _ = call("GET", f"/users/{row['user_id']}")
    assert r.status_code == int(row["expected_status"])


def test_post_1_belongs_to_user_1(call):
    r, _ = call("GET", "/posts/1")
    assert r.status_code == 200
    assert r.json()["userId"] == 1

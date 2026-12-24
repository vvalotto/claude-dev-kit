"""Integration tests: the real client against the demo backend."""
import pytest

from webapp.api_client import APIClient, BackendError

POST = {'title': 'Título', 'content': 'Line 1\n\n  Line 2', 'author': 'Ana Ñandú'}


def test_create_and_get(api_client):
    """What is created is read back unchanged, with its ID and date."""
    created = api_client.create_post(POST)

    assert created['id'] == 1
    assert {name: created[name] for name in POST} == POST
    assert api_client.get_post(1) == created


def test_get_posts_newest_first_by_page(api_client):
    """The backend pages the list."""
    for number in range(1, 13):
        api_client.create_post({**POST, 'title': f'Post {number}'})

    second_page = api_client.get_posts(page=2, per_page=10)

    assert [post['title'] for post in second_page['data']] == ['Post 2', 'Post 1']
    assert second_page['total'] == 12


def test_update_keeps_the_creation_date(api_client):
    """Editing does not make the post new."""
    created = api_client.create_post(POST)

    assert api_client.update_post(1, {**POST, 'title': 'Nuevo'}) is True
    assert api_client.get_post(1) == {**created, 'title': 'Nuevo'}


def test_delete(api_client):
    """A deleted post does not exist any more."""
    api_client.create_post(POST)

    assert api_client.delete_post(1) is True
    assert api_client.get_post(1) is None
    assert api_client.delete_post(1) is False


def test_rejected_post_is_a_backend_error(api_client):
    """The backend validates on its own."""
    with pytest.raises(BackendError):
        api_client.create_post({**POST, 'title': ''})


def test_stopped_backend_is_a_backend_error():
    """Nobody listens on port 1."""
    with pytest.raises(BackendError):
        APIClient('http://127.0.0.1:1', timeout=1).get_posts(page=1, per_page=10)

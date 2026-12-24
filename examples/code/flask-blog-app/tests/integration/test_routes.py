"""Integration tests for the routes, with a double of the APIClient."""
import re

import pytest

from webapp import create_app
from webapp.api_client import BackendError
from webapp.config import TestingConfig

POST = {
    'id': 1,
    'title': 'Sample Post',
    'content': 'This is sample content for testing purposes.',
    'author': 'Test Author',
    'created_at': '2026-02-16T14:39:00+00:00',
}
FORM = {'title': 'New Post', 'content': 'New content here', 'author': 'New Author'}


class TestIndex:
    """GET /"""

    def test_empty(self, client, api):
        """Without posts there is an invitation to write the first."""
        api.get_posts.return_value = {'data': [], 'total': 0}

        response = client.get('/')

        assert response.status_code == 200
        assert 'No hay posts disponibles' in response.text
        assert 'Crear Post' in response.text

    def test_with_posts(self, client, api):
        """Each post shows its title, author and date."""
        api.get_posts.return_value = {'data': [POST], 'total': 1}

        page = client.get('/').text

        assert 'Sample Post' in page
        assert 'Test Author' in page
        assert '16/02/2026 14:39' in page

    def test_middle_page_links_to_both_sides(self, client, api):
        """The page asked for is the one requested to the backend."""
        api.get_posts.return_value = {'data': [POST], 'total': 25}

        page = client.get('/?page=2').text

        api.get_posts.assert_called_once_with(page=2, per_page=10)
        assert 'Página 2 de 3' in page
        assert '/?page=1' in page
        assert '/?page=3' in page

    @pytest.mark.parametrize('value', ['0', '-1', 'x'])
    def test_invalid_page_shows_the_first(self, client, api, value):
        """An invalid number does not break the page."""
        api.get_posts.return_value = {'data': [], 'total': 0}

        assert client.get(f'/?page={value}').status_code == 200
        api.get_posts.assert_called_once_with(page=1, per_page=10)


class TestDetail:
    """GET /post/<id>"""

    def test_existing_post(self, client, api):
        """The post is shown with its actions."""
        api.get_post.return_value = POST

        page = client.get('/post/1').text

        assert POST['content'] in page
        assert 'Editar' in page
        assert 'Eliminar' in page

    def test_content_is_escaped(self, client, api):
        """The HTML written by a user is shown, not executed."""
        api.get_post.return_value = {**POST, 'content': '<script>alert(1)</script>\nend'}

        page = client.get('/post/1').text

        assert '<script>' not in page
        assert '&lt;script&gt;alert(1)&lt;/script&gt;\nend' in page


class TestCreate:
    """GET and POST /post/new"""

    def test_form(self, client):
        """The form has the three fields."""
        page = client.get('/post/new').text

        assert 'Crear Nuevo Post' in page
        for name in FORM:
            assert f'name="{name}"' in page

    def test_valid_form_creates_the_post(self, client, api):
        """After creating, the user sees the new post."""
        api.create_post.return_value = POST

        response = client.post('/post/new', data=FORM)

        api.create_post.assert_called_once_with(FORM)
        assert response.status_code == 302
        assert response.location == '/post/1'

    def test_invalid_form_shows_the_errors(self, client, api):
        """An invalid post never reaches the backend."""
        page = client.post('/post/new', data={**FORM, 'title': '', 'content': 'ABC'}).text

        assert 'El título es requerido' in page
        assert 'El contenido debe tener al menos 10 caracteres' in page
        api.create_post.assert_not_called()


class TestEdit:
    """GET and POST /post/<id>/edit"""

    def test_form_has_the_current_data(self, client, api):
        """The user edits over what is written."""
        api.get_post.return_value = POST

        page = client.get('/post/1/edit').text

        for name in FORM:
            assert POST[name] in page

    def test_valid_form_updates_the_post(self, client, api):
        """What the user wrote wins over the current data."""
        api.get_post.return_value = POST

        response = client.post('/post/1/edit', data=FORM)

        api.update_post.assert_called_once_with(1, FORM)
        assert response.location == '/post/1'

    def test_invalid_form_does_not_update(self, client, api):
        """The errors are shown on the same page."""
        api.get_post.return_value = POST

        assert '10 caracteres' in client.post('/post/1/edit', data={**FORM, 'content': 'x'}).text
        api.update_post.assert_not_called()

    def test_post_deleted_meanwhile(self, client, api):
        """Another user deleted the post while this one was editing."""
        api.get_post.return_value = POST
        api.update_post.return_value = False

        assert client.post('/post/1/edit', data=FORM).location == '/'


class TestDelete:
    """GET and POST /post/<id>/delete"""

    def test_asks_for_confirmation(self, client, api):
        """Opening the page deletes nothing."""
        api.get_post.return_value = POST

        page = client.get('/post/1/delete').text

        assert 'Confirmar Eliminación' in page
        assert 'Sample Post' in page
        api.delete_post.assert_not_called()

    def test_confirmation_deletes(self, client, api):
        """After deleting, the user goes back to the list."""
        api.get_post.return_value = POST

        response = client.post('/post/1/delete')

        api.delete_post.assert_called_once_with(1)
        assert response.location == '/'


@pytest.mark.parametrize('path', ['/post/999', '/post/999/edit', '/post/999/delete'])
def test_missing_post_goes_back_to_the_list(client, api, path):
    """The user is told that the post does not exist."""
    api.get_post.return_value = None
    api.get_posts.return_value = {'data': [], 'total': 0}

    response = client.get(path, follow_redirects=True)

    assert response.request.path == '/'
    assert 'Post no encontrado' in response.text


def test_backend_error_shows_a_friendly_page(client, api):
    """The user does not see the technical detail."""
    api.get_posts.side_effect = BackendError('http://backend refused')

    response = client.get('/')

    assert response.status_code == 503
    assert 'El blog no está disponible' in response.text
    assert 'refused' not in response.text


def test_unknown_address_shows_the_404_page(client):
    """The error page keeps the layout of the site."""
    response = client.get('/unknown')

    assert response.status_code == 404
    assert 'La página que buscás no existe' in response.text


class TestCsrf:
    """CSRF protection, off in the other tests."""

    @pytest.fixture
    def client(self):
        """Client of an application with CSRF on."""

        class WithCsrf(TestingConfig):
            """The real protection."""

            WTF_CSRF_ENABLED = True

        return create_app(WithCsrf).test_client()

    def test_delete_without_token_is_rejected(self, client, api):
        """Another site cannot delete posts for the user."""
        api.get_post.return_value = POST

        client.post('/post/1/delete')

        api.delete_post.assert_not_called()

    def test_delete_with_the_token_of_the_page(self, client, api):
        """The confirmation page carries a valid token."""
        api.get_post.return_value = POST
        page = client.get('/post/1/delete').text
        token = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', page)[1]

        client.post('/post/1/delete', data={'csrf_token': token})

        api.delete_post.assert_called_once_with(1)

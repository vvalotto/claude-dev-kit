"""Step definitions of US-056: the webapp against the demo backend."""
import html
import re
from types import SimpleNamespace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from webapp import create_app
from webapp.config import TestingConfig

scenarios('US-056-blog.feature')

# The scenarios name the buttons in English; the site is in Spanish.
LABELS = {'Edit': 'Editar', 'Delete': 'Eliminar'}


@pytest.fixture
def client(backend_url):
    """Browser of the user, on a webapp connected to the demo backend."""

    class Config(TestingConfig):
        """Configuration that points to the demo backend."""

        API_BASE_URL = backend_url

    return create_app(Config).test_client()


@pytest.fixture
def browser():
    """What the user has in front: the page, the post and the form."""
    return SimpleNamespace(response=None, post_id=None, form={})


def _form_values(page: str) -> dict[str, str]:
    """Read the values that an edit form brings."""
    values = dict(re.findall(r'<input[^>]*name="(\w+)"[^>]*value="([^"]*)"', page))
    values.update(re.findall(r'<textarea[^>]*name="(\w+)"[^>]*>\r?\n?(.*?)</textarea>', page, re.S))
    return {name: html.unescape(value) for name, value in values.items() if name != 'submit'}


def _fill(browser, datatable) -> None:
    for name, value in datatable[1:]:
        browser.form[name] = value


@given('the blog application is running')
def app_running(client):
    """The application answers."""
    assert client.get('/').status_code == 200


@given('the following posts exist:')
def create_posts_from_table(api_client, datatable):
    """Create one post per row."""
    header, *rows = datatable
    for row in rows:
        api_client.create_post(dict(zip(header, row)))


@given(parsers.parse('a post exists with title "{title}" content "{content}" author "{author}"'))
def create_single_post(api_client, title, content, author):
    """Create a post."""
    api_client.create_post({'title': title, 'content': content, 'author': author})


@given(parsers.parse('{count:d} posts exist in the system'))
def create_multiple_posts(api_client, count):
    """Create several posts."""
    for number in range(1, count + 1):
        api_client.create_post(
            {'title': f'Post Number {number}', 'content': 'Some content', 'author': 'Ana'}
        )


@when('I visit the home page')
def visit_index(client, browser):
    """Open the list."""
    browser.response = client.get('/')


@when('I visit the post creation page')
def visit_create_page(client, browser):
    """Open the creation form."""
    browser.response = client.get('/post/new')


@when(parsers.parse('I click on the post "{title}"'))
def click_post(client, browser, title):
    """Find the post in the list and follow its link."""
    link = re.search(rf'href="/post/(\d+)">{re.escape(title)}<', client.get('/').text)
    browser.post_id = int(link[1])
    browser.response = client.get(f'/post/{browser.post_id}')


@when(parsers.parse('I click on "{link_text}"'))
def click_link(client, browser, link_text):
    """Follow a link of the current page."""
    link = re.search(rf'<a href="([^"]+)"[^>]*>{re.escape(link_text)}', browser.response.text)
    browser.response = client.get(html.unescape(link[1]))


@when(parsers.re('I click "(?P<button>Edit|Delete)"'))
def click_action(client, browser, button):
    """Follow a link of the post page."""
    click_link(client, browser, LABELS[button])
    browser.form = _form_values(browser.response.text)


@when(parsers.re('I click "(?:Save|Update)"'))
def submit_form(client, browser):
    """Send the form to the address of the current page."""
    path = browser.response.request.path
    browser.response = client.post(path, data=browser.form, follow_redirects=True)


@when('I fill the form with:')
@when('I modify the form with:')
def fill_form(browser, datatable):
    """Write in the fields of the table."""
    _fill(browser, datatable)


@when('I confirm deletion')
def confirm_delete(client, browser):
    """Send the confirmation form."""
    path = browser.response.request.path
    browser.response = client.post(path, follow_redirects=True)


@when('I cancel deletion')
def cancel_delete(client, browser):
    """Follow the cancel link."""
    click_link(client, browser, 'Cancelar')


@then(parsers.parse('I see the message "{text}"'))
@then(parsers.parse('I see the success message "{text}"'))
@then(parsers.parse('I see the error message "{text}"'))
@then(parsers.parse('I see the post "{text}"'))
@then(parsers.parse('I see the title "{text}"'))
@then(parsers.parse('I see the content "{text}"'))
@then(parsers.parse('I see the author "{text}"'))
def see_text(browser, text):
    """The page shows the text."""
    assert text in browser.response.text


@then(parsers.parse('I see a link to "{link_text}"'))
def see_link(browser, link_text):
    """The page has a link with that text."""
    assert re.search(rf'<a [^>]*>{re.escape(link_text)}', browser.response.text)


@then(parsers.re('I see an? "(?P<button>Edit|Delete)" button'))
def see_button(browser, button):
    """The post page offers the action."""
    see_link(browser, LABELS[button])


@then(parsers.parse('I see {count:d} posts in the list'))
@then(parsers.parse('I see {count:d} posts on the first page'))
@then(parsers.parse('I see {count:d} posts on the second page'))
def see_post_count(browser, count):
    """The page lists that many posts."""
    assert browser.response.text.count('<article class="post-card">') == count


@then('I see the creation date')
def see_creation_date(browser):
    """The page shows a date."""
    assert re.search(r'\d{2}/\d{2}/\d{4} \d{2}:\d{2}', browser.response.text)


@then('I see a creation form')
@then('I stay on the creation page')
def see_creation_form(browser):
    """The creation form is on screen."""
    assert browser.response.request.path == '/post/new'
    assert 'Crear Nuevo Post' in browser.response.text


@then('I see the edit form with current data')
def see_edit_form_with_data(browser):
    """The form brings the data of the post."""
    assert browser.form['title'] == 'Original Post'
    assert browser.form['content'] == 'Original content'
    assert browser.form['author'] == 'Editor Test'


@then(parsers.parse('I see the post "{title}" in the list'))
def see_post_in_list(client, title):
    """The list shows the post."""
    assert f'>{title}</a>' in client.get('/').text


@then(parsers.parse('I do not see the post "{title}" in the list'))
def not_see_post(client, title):
    """The list does not show the post."""
    assert f'>{title}</a>' not in client.get('/').text


@then(parsers.parse('I see the post "{title}" with content "{content}"'))
def see_post_with_content(browser, title, content):
    """The page shows both."""
    see_text(browser, title)
    see_text(browser, content)


@then('I see the delete confirmation page')
def see_delete_confirmation_page(browser):
    """The user has to confirm."""
    assert 'Confirmar Eliminación' in browser.response.text


@then(parsers.parse('I see the confirmation message for "{title}"'))
def see_delete_confirmation_message(browser, title):
    """The message names the post."""
    assert f'¿Está seguro que desea eliminar el post <strong>"{title}"' in browser.response.text

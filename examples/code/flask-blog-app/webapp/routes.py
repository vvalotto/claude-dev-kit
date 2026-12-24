"""Routes of the web application. They return HTML."""
from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from webapp.api_client import APIClient
from webapp.forms import DeleteForm, PostForm
from webapp.helpers import count_pages

POSTS_PER_PAGE = 10

main_bp = Blueprint('main', __name__)


def _api() -> APIClient:
    """Return the backend client, set up from the configuration."""
    return APIClient(current_app.config['API_BASE_URL'], current_app.config['API_TIMEOUT'])


def _post_not_found():
    """Go back to the list telling that the post does not exist."""
    flash('Post no encontrado', 'error')
    return redirect(url_for('main.index'))


@main_bp.route('/')
def index():
    """Display a page of the list of posts."""
    page = max(request.args.get('page', 1, type=int), 1)
    posts = _api().get_posts(page=page, per_page=POSTS_PER_PAGE)

    return render_template(
        'posts/index.html',
        posts=posts['data'],
        page=page,
        total_pages=count_pages(posts['total'], POSTS_PER_PAGE),
        total_posts=posts['total'],
    )


@main_bp.route('/post/<int:post_id>')
def post_detail(post_id: int):
    """Display a post."""
    post = _api().get_post(post_id)
    if post is None:
        return _post_not_found()

    return render_template('posts/detail.html', post=post)


@main_bp.route('/post/new', methods=['GET', 'POST'])
def post_create():
    """Display the creation form (GET) and create the post (POST)."""
    form = PostForm()

    if form.validate_on_submit():
        post = _api().create_post(form.to_post())
        flash('Post creado exitosamente', 'success')
        return redirect(url_for('main.post_detail', post_id=post['id']))

    return render_template('posts/form.html', form=form, mode='create')


@main_bp.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
def post_edit(post_id: int):
    """Display the edit form with the current data (GET) and update the post (POST)."""
    api = _api()
    post = api.get_post(post_id)
    if post is None:
        return _post_not_found()

    form = PostForm(data=post)

    if form.validate_on_submit():
        if not api.update_post(post_id, form.to_post()):
            return _post_not_found()
        flash('Post actualizado exitosamente', 'success')
        return redirect(url_for('main.post_detail', post_id=post_id))

    return render_template('posts/form.html', form=form, mode='edit', post=post)


@main_bp.route('/post/<int:post_id>/delete', methods=['GET', 'POST'])
def post_delete(post_id: int):
    """Ask for confirmation (GET) and delete the post (POST)."""
    api = _api()
    post = api.get_post(post_id)
    if post is None:
        return _post_not_found()

    form = DeleteForm()

    if form.validate_on_submit():
        api.delete_post(post_id)
        flash('Post eliminado exitosamente', 'success')
        return redirect(url_for('main.index'))

    return render_template('posts/confirm_delete.html', form=form, post=post)

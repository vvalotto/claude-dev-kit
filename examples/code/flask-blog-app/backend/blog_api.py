"""
Minimal posts API, in memory, so the webapp has a backend to talk to.

It stands for the real backend, which would be another project (for
example, one built with the flask-rest or fastapi-rest profile). The
webapp never imports this module: it only knows its URL.

Run it with: python -m backend.blog_api
"""

from datetime import datetime, timezone

from flask import Flask, jsonify, request

FIELDS = ('title', 'content', 'author')


def create_backend() -> Flask:
    """Create the posts API with an empty storage."""
    app = Flask(__name__)
    posts: dict[int, dict] = {}
    last_id = 0

    def valid_fields() -> dict | None:
        data = request.get_json()
        fields = {name: data.get(name) for name in FIELDS}
        return fields if all(fields.values()) else None

    @app.get('/api/posts')
    def list_posts():
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        start = (page - 1) * per_page
        newest_first = sorted(posts.values(), key=lambda post: -post['id'])
        return jsonify({
            'data': newest_first[start:start + per_page],
            'total': len(posts),
            'page': page,
            'per_page': per_page,
        })

    @app.get('/api/posts/<int:post_id>')
    def get_post(post_id: int):
        if post_id not in posts:
            return jsonify({'error': 'Post not found'}), 404
        return jsonify(posts[post_id])

    @app.post('/api/posts')
    def create_post():
        nonlocal last_id
        fields = valid_fields()
        if fields is None:
            return jsonify({'error': 'title, content and author are required'}), 400
        last_id += 1
        created_at = datetime.now(timezone.utc).isoformat()
        posts[last_id] = {'id': last_id, **fields, 'created_at': created_at}
        return jsonify(posts[last_id]), 201

    @app.put('/api/posts/<int:post_id>')
    def update_post(post_id: int):
        if post_id not in posts:
            return jsonify({'error': 'Post not found'}), 404
        fields = valid_fields()
        if fields is None:
            return jsonify({'error': 'title, content and author are required'}), 400
        posts[post_id].update(fields)
        return jsonify(posts[post_id])

    @app.delete('/api/posts/<int:post_id>')
    def delete_post(post_id: int):
        if posts.pop(post_id, None) is None:
            return jsonify({'error': 'Post not found'}), 404
        return '', 204

    return app


if __name__ == '__main__':
    create_backend().run(port=5050)

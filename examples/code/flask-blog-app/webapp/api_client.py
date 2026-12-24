"""HTTP client of the blog backend: the only module that uses requests."""
from typing import Any, Dict, Optional

import requests


class BackendError(Exception):
    """The backend did not answer, or answered with an error."""


class APIClient:
    """
    Client of the posts API.

    Args:
        base_url: Address of the backend
        timeout: Seconds to wait for an answer
    """

    def __init__(self, base_url: str, timeout: float) -> None:
        self._posts_url = f'{base_url}/api/posts'
        self._timeout = timeout

    def get_posts(self, page: int, per_page: int) -> Dict[str, Any]:
        """Return a page of posts: its data and the total."""
        params = {'page': page, 'per_page': per_page}
        return self._request('GET', self._posts_url, params=params).json()

    def get_post(self, post_id: int) -> Optional[Dict[str, Any]]:
        """Return a post, or None if it does not exist."""
        response = self._request('GET', self._url(post_id))
        return None if response.status_code == 404 else response.json()

    def create_post(self, post: Dict[str, str]) -> Dict[str, Any]:
        """Create a post and return it with its ID."""
        return self._request('POST', self._posts_url, json=post).json()

    def update_post(self, post_id: int, post: Dict[str, str]) -> bool:
        """Update a post. Return False if it does not exist."""
        return self._request('PUT', self._url(post_id), json=post).status_code != 404

    def delete_post(self, post_id: int) -> bool:
        """Delete a post. Return False if it does not exist."""
        return self._request('DELETE', self._url(post_id)).status_code != 404

    def _url(self, post_id: int) -> str:
        return f'{self._posts_url}/{post_id}'

    def _request(self, method: str, url: str, **kwargs: Any) -> requests.Response:
        """
        Send a request. A 404 on a post is an answer, not an error.

        Raises:
            BackendError: On network errors, timeouts and HTTP errors
        """
        try:
            response = requests.request(method, url, timeout=self._timeout, **kwargs)
            if response.status_code != 404 or url == self._posts_url:
                response.raise_for_status()
        except requests.RequestException as error:
            raise BackendError(str(error)) from error
        return response

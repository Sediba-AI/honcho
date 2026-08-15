"""Server liveness + basic contract checks."""
import requests


def test_health_endpoint(base_url):
    r = requests.get(f"{base_url}/health", timeout=5)
    assert r.status_code == 200


def test_root_rejects_get_with_404_not_500(base_url):
    # The root path has no handler; it should 404, not crash the server.
    r = requests.get(f"{base_url}/", timeout=5)
    assert r.status_code in (404, 405)
    # And the server must still be alive afterwards.
    assert requests.get(f"{base_url}/health", timeout=5).status_code == 200

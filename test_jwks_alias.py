import requests
from tests._server_util import start_server_once

def test_jwks_alias_path_also_works():
    start_server_once()
    r = requests.get("http://127.0.0.1:8080/jwks", timeout=2)
    assert r.status_code == 200
    body = r.json()
    assert "keys" in body and len(body["keys"]) == 1

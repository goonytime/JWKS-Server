import requests, jwt
from tests._server_util import start_server_once

def test_auth_returns_token_with_key_identifier_in_header():
    start_server_once()
    r = requests.post("http://127.0.0.1:8080/auth", timeout=2)
    r.raise_for_status()
    token = r.text.strip()
    header = jwt.get_unverified_header(token)
    assert header.get("kid") == "goodKID"
    assert header.get("alg") == "RS256"

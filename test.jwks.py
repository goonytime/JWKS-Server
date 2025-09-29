import requests
from tests._server_util import start_server_once

def test_jwks_only_unexpired_keys():
    start_server_once()
    r = requests.get("http://127.0.0.1:8080/.well-known/jwks.json", timeout=2)
    r.raise_for_status()
    body = r.json()
    assert "keys" in body and isinstance(body["keys"], list)
    assert len(body["keys"]) == 1
    k = body["keys"][0]
    for field in ("kty", "n", "e", "alg", "kid", "use"):
        assert field in k
    assert k["kty"] == "RSA"
    assert k["use"] == "sig"


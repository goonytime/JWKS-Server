import time, requests, jwt
from jwt import ExpiredSignatureError
from tests._server_util import start_server_once

def test_expired_true_returns_expired_token_signed_by_expired_key():
    start_server_once()
    r = requests.post("http://127.0.0.1:8080/auth?expired=true", timeout=2)
    r.raise_for_status()
    token = r.text.strip()

    header = jwt.get_unverified_header(token)
    assert header.get("kid") == "expiredKID"

    unverified = jwt.decode(token, options={"verify_signature": False, "verify_exp": False})
    assert "exp" in unverified
    assert unverified["exp"] < int(time.time())

    try:
        jwt.decode(token, options={"verify_signature": False, "verify_exp": True})
        assert False, "Expected ExpiredSignatureError"
    except ExpiredSignatureError:
        pass



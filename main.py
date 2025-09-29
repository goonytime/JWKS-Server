
from http.server import BaseHTTPRequestHandler, HTTPServer
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from urllib.parse import urlparse, parse_qs
import base64
import json
import jwt
import time


#server configuration

hostName = "localhost"   # tests hit http://localhost:8080
serverPort = 8080
ISSUER = "jwks-basic-server"
ALGORITHM = "RS256"


#key generation

active_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
expired_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)

#private keys for signing operations
active_pem = active_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption()
)
expired_pem = expired_key.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.TraditionalOpenSSL,
    encryption_algorithm=serialization.NoEncryption()
)

active_numbers = active_key.private_numbers()

ACTIVE_KID = "goodKID"
EXPIRED_KID = "expiredKID"

def int_to_base64(value: int) -> str:
    """Convert a nonnegative integer to a Base64URL-encoded string without padding."""
    value_hex = format(value, 'x')
    if len(value_hex) % 2 == 1:
        value_hex = '0' + value_hex
    value_bytes = bytes.fromhex(value_hex)
    encoded = base64.urlsafe_b64encode(value_bytes).rstrip(b'=')
    return encoded.decode('utf-8')


#request handler

class MyServer(BaseHTTPRequestHandler):
    # Block unsupported methods to be explicit about the RESTful interface
    def do_PUT(self):
        self.send_response(405); self.end_headers()

    def do_PATCH(self):
        self.send_response(405); self.end_headers()

    def do_DELETE(self):
        self.send_response(405); self.end_headers()

    def do_HEAD(self):
        self.send_response(405); self.end_headers()

    def do_POST(self):
        parsed_path = urlparse(self.path)
        params = parse_qs(parsed_path.query)

        if parsed_path.path == "/auth":
            
            use_expired = 'expired' in params

            now = int(time.time())
            if use_expired:
                signing_pem = expired_pem
                kid = EXPIRED_KID
                exp_epoch = now - 3600       
                iat_epoch = now - 2 * 3600  
            else:
                signing_pem = active_pem
                kid = ACTIVE_KID
                exp_epoch = now + 3600       
                iat_epoch = now              

            
            token_payload = {
                "iss": ISSUER,
                "iat": iat_epoch,
                "exp": exp_epoch,
                "sub": "demo-user",
                "scope": "demo"
            }

            
            headers = {
                "kid": kid,
                "typ": "JWT",
                "alg": ALGORITHM
            }

            encoded_token = jwt.encode(token_payload, signing_pem, algorithm=ALGORITHM, headers=headers)

            
            self.send_response(200)
            self.send_header("Content-Type", "application/jwt")
            self.end_headers()
            self.wfile.write(encoded_token.encode("utf-8"))
            return

        
        self.send_response(405)
        self.end_headers()

    def do_GET(self):
        parsed_path = urlparse(self.path)

       
        if parsed_path.path in ("/.well-known/jwks.json", "/jwks"):
            
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()

            keys = {
                "keys": [
                    {
                        "alg": ALGORITHM,
                        "kty": "RSA",
                        "use": "sig",
                        "kid": ACTIVE_KID,
                        "n": int_to_base64(active_numbers.public_numbers.n),
                        "e": int_to_base64(active_numbers.public_numbers.e),
                    }
                ]
            }

            self.wfile.write(bytes(json.dumps(keys), "utf-8"))
            return

        
        self.send_response(405)
        self.end_headers()


if __name__ == "__main__":
    webServer = HTTPServer((hostName, serverPort), MyServer)
    try:
        print(f"Serving on http://{hostName}:{serverPort}")
        webServer.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        webServer.server_close()



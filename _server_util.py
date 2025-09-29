import threading, time, socket
import main as app

def _port_open(host: str, port: int, timeout: float = 0.05) -> bool:
    with socket.socket() as s:
        s.settimeout(timeout)
        try:
            s.connect((host, port))
            return True
        except OSError:
            return False

def start_server_once(host="127.0.0.1", port=8080):
    if _port_open(host, port):
        return None  

    def _runner():
        try:
            server = app.HTTPServer((app.hostName, app.serverPort), app.MyServer)
            app.webServer = server
            server.serve_forever()
        except OSError:
            pass  
    t = threading.Thread(target=_runner, daemon=True)
    t.start()
    for _ in range(40):  
        if _port_open(host, port):
            return t
        time.sleep(0.05)
    raise RuntimeError("Server did not open port in time")

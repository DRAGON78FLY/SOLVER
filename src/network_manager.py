import socket
import threading
import json

class NetworkManager:
    def __init__(self):
        self.socket = None
        self.conn = None
        self.addr = None
        self.is_server = False
        self.connected = False
        self.receive_thread = None
        self.received_data = []

    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    def start_server(self, port=5555):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.bind(('', port))
            self.socket.listen(1)
            self.is_server = True
            print(f"Server started on port {port}. Waiting for connection...")
            
            # Connection is blocking, so we'll wait in a thread if needed, 
            # but for now we'll handle it in the UI flow.
            return True
        except Exception as e:
            print(f"Error starting server: {e}")
            return False

    def accept_connection(self):
        try:
            self.socket.settimeout(1.0) # Non-blocking accept
            self.conn, self.addr = self.socket.accept()
            self.connected = True
            print(f"Connected to {self.addr}")
            self.start_receiving()
            return True
        except socket.timeout:
            return False
        except Exception as e:
            print(f"Error accepting connection: {e}")
            return False

    def connect_to_server(self, host, port=5555):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.conn = self.socket
            self.is_server = False
            self.connected = True
            print(f"Connected to server at {host}")
            self.start_receiving()
            return True
        except Exception as e:
            print(f"Error connecting to server: {e}")
            return False

    def start_receiving(self):
        self.receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
        self.receive_thread.start()

    def _receive_loop(self):
        while self.connected:
            try:
                data = self.conn.recv(1024).decode()
                if not data:
                    self.connected = False
                    break
                self.received_data.append(json.loads(data))
            except Exception as e:
                print(f"Receive error: {e}")
                self.connected = False
                break

    def send_data(self, data):
        if self.connected:
            try:
                self.conn.send(json.dumps(data).encode())
                return True
            except Exception as e:
                print(f"Send error: {e}")
                self.connected = False
        return False

    def disconnect(self):
        self.connected = False
        if self.conn:
            self.conn.close()
        if self.socket:
            self.socket.close()
        self.conn = None
        self.socket = None

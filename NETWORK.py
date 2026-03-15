import socket
import json
import threading
 
SERVER_IP = "192.168.0.100"   # <-- Đổi thành IP server nếu chơi qua mạng
SERVER_PORT = 5555
 
class Network:
    def __init__(self):
        self.conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.conn.settimeout(10)
        self.connected = False
        self._recv_callbacks = []
        self._lock = threading.Lock()
 
    def connect(self):
        try:
            self.conn.connect((SERVER_IP, SERVER_PORT))
            self.conn.settimeout(None)
            self.connected = True
            return True
        except Exception as e:
            print(f"[NET] Loi Ket loi: {e}")
            return False
 
    def send(self, data):
        try:
            msg = json.dumps(data).encode()
            self.conn.sendall(len(msg).to_bytes(4, 'big') + msg)
            return True
        except:
            self.connected = False
            return False
 
    def recv(self):
        try:
            raw_len = self.conn.recv(4)
            if not raw_len: return None
            length = int.from_bytes(raw_len, 'big')
            data = b""
            while len(data) < length:
                chunk = self.conn.recv(length - len(data))
                if not chunk: return None
                data += chunk
            return json.loads(data.decode())
        except:
            self.connected = False
            return None
 
    def close(self):
        try:
            self.conn.close()
        except:
            pass
        self.connected = False
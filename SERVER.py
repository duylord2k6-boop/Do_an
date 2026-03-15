
import socket
import threading
import json

HOST = "0.0.0.0"
PORT = 5555

rooms = {}       # room_id -> {"players": [conn1, conn2], "board": ..., "turn": 1, "names": []}
rooms_lock = threading.Lock()

def send(conn, data):
    try:
        msg = json.dumps(data).encode()
        conn.sendall(len(msg).to_bytes(4, 'big') + msg)
    except:
        pass

def recv(conn):
    try:
        raw_len = conn.recv(4)
        if not raw_len: return None
        length = int.from_bytes(raw_len, 'big')
        data = b""
        while len(data) < length:
            chunk = conn.recv(length - len(data))
            if not chunk: return None
            data += chunk
        return json.loads(data.decode())
    except:
        return None

def handle_client(conn, addr):
    print(f"[+] Kết nối từ {addr}")
    try:
        msg = recv(conn)
        if not msg:
            conn.close()
            return

        action = msg.get("action")
        player_name = msg.get("name", "Player")

        if action == "create":
            room_id = msg.get("room_id")
            with rooms_lock:
                if room_id in rooms:
                    send(conn, {"status": "error", "msg": "Phong da ton tai!"})
                    conn.close()
                    return
                rooms[room_id] = {
                    "players": [conn, None],
                    "board": [[0]*15 for _ in range(15)],
                    "turn": 0,       # index 0 = người tạo phòng
                    "names": [player_name, ""],
                    "game_over": False
                }
            send(conn, {"status": "waiting", "msg": "Phong da tao! Doi doi thu...", "player_index": 0})
            print(f"[ROOM] Tao phong '{room_id}' bởi {player_name}")
            # Chờ đối thủ vào
            _play_loop(room_id, conn, 0)

        elif action == "join":
            room_id = msg.get("room_id")
            with rooms_lock:
                if room_id not in rooms:
                    send(conn, {"status": "error", "msg": "Khong tim thay phong!"})
                    conn.close()
                    return
                room = rooms[room_id]
                if room["players"][1] is not None:
                    send(conn, {"status": "error", "msg": "Phong da day!"})
                    conn.close()
                    return
                room["players"][1] = conn
                room["names"][1] = player_name

            # Thông báo cho cả hai
            room = rooms[room_id]
            send(room["players"][0], {
                "status": "start",
                "player_index": 0,
                "names": room["names"],
                "msg": f"{player_name} da vao phong!"
            })
            send(conn, {
                "status": "start",
                "player_index": 1,
                "names": room["names"],
                "msg": f"Đã vào phòng của {room['names'][0]}!"
            })
            print(f"[ROOM] '{room_id}': {room['names'][0]} vs {player_name} - Bắt đầu!")
            _play_loop(room_id, conn, 1)

        elif action == "list":
            with rooms_lock:
                available = [rid for rid, r in rooms.items() if r["players"][1] is None]
            send(conn, {"status": "ok", "rooms": available})
            conn.close()

    except Exception as e:
        print(f"[ERR] {e}")
        conn.close()

def _play_loop(room_id, conn, player_index):
    """Vòng lặp nhận nước đi từ player_index và relay sang player kia"""
    while True:
        msg = recv(conn)
        if msg is None:
            # Ngắt kết nối
            with rooms_lock:
                if room_id in rooms:
                    room = rooms[room_id]
                    other = room["players"][1 - player_index]
                    if other:
                        send(other, {"status": "opponent_left"})
                    del rooms[room_id]
            print(f"[ROOM] '{room_id}' đóng (player {player_index} ngắt kết nối)")
            break

        action = msg.get("action")

        if action == "move":
            with rooms_lock:
                if room_id not in rooms: break
                room = rooms[room_id]
                if room["turn"] != player_index: continue
                x, y = msg["x"], msg["y"]
                if room["board"][x][y] != 0: continue
                room["board"][x][y] = player_index + 1
                room["turn"] = 1 - player_index

                # Kiểm tra thắng
                winner = check_winner(room["board"], x, y, player_index + 1)
                draw_check = all(room["board"][i][j] != 0 for i in range(15) for j in range(15))

                move_msg = {
                    "action": "move",
                    "x": x, "y": y,
                    "player": player_index,
                    "winner": winner,
                    "draw": draw_check and not winner
                }
                send(room["players"][0], move_msg)
                send(room["players"][1], move_msg)
                if winner or draw_check:
                    room["game_over"] = True

        elif action == "reset":
            with rooms_lock:
                if room_id not in rooms: break
                room = rooms[room_id]
                room["board"] = [[0]*15 for _ in range(15)]
                room["turn"] = 0
                room["game_over"] = False
                reset_msg = {"action": "reset"}
                send(room["players"][0], reset_msg)
                send(room["players"][1], reset_msg)

        elif action == "quit":
            with rooms_lock:
                if room_id in rooms:
                    room = rooms[room_id]
                    other = room["players"][1 - player_index]
                    if other:
                        send(other, {"status": "opponent_left"})
                    del rooms[room_id]
            break

def check_winner(board, lx, ly, val):
    directions = [(1,0),(0,1),(1,1),(1,-1)]
    for dx, dy in directions:
        count = 1
        for sign in [1, -1]:
            nx, ny = lx + sign*dx, ly + sign*dy
            while 0 <= nx < 15 and 0 <= ny < 15 and board[nx][ny] == val:
                count += 1
                nx += sign*dx
                ny += sign*dy
        if count >= 5:
            return val
    return 0

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[SERVER] Dang chay tai {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    main()

import pygame
import threading
from NETWORK import Network
 
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0  )
RED     = (255, 50,  50 )
GREEN   = (0,   200, 0  )
GRAY    = (180, 180, 180)
YELLOW  = (255, 220, 0  )
DARK    = (30,  30,  30 )
BLUE    = (80,  140, 255)
WIDTH_SCREEN, HEIGHT_SCREEN = 800, 600
 
 
def run_fill_room():
    screen = pygame.display.set_mode((WIDTH_SCREEN, HEIGHT_SCREEN))
    pygame.display.set_caption("VAO PHONG")
    FONT_BIG = pygame.font.SysFont("arialblack", 32)
    FONT_MED = pygame.font.SysFont("arialblack", 22)
    FONT_SML = pygame.font.SysFont("arialblack", 18)
 
    state       = "input"
    name_input  = ""
    room_input  = ""
    active_box  = "name"
    status_msg  = ""
    room_list   = []
    net         = None
    result      = {"screen": None}
 
    name_rect    = pygame.Rect(200, 160, 400, 45)
    room_rect    = pygame.Rect(200, 250, 300, 45)
    refresh_rect = pygame.Rect(515, 250, 85, 45)
    join_rect    = pygame.Rect(250, 340, 300, 55)
    back_rect    = pygame.Rect(10,  560, 120, 32)
 
    def fetch_rooms():
        nonlocal room_list, status_msg
        try:
            tmp = Network()
            if tmp.connect():
                tmp.send({"action": "list"})
                resp = tmp.recv()
                tmp.close()
                if resp and resp.get("status") == "ok":
                    room_list = resp.get("rooms", [])
                    status_msg = f"Tim thay {len(room_list)} phong."
                    return
            status_msg = "Khong the lay danh sach phong."
        except:
            status_msg = "Loi khi lay danh sach phong"
 
    def do_join():
        nonlocal net, state, status_msg
        net = Network()
        if not net.connect():
            state = "error"; status_msg = "Khong the ket noi server!"; return
        net.send({"action": "join", "room_id": room_input.strip(), "name": name_input.strip() or "Player2"})
        resp = net.recv()
        if not resp:
            state = "error"; status_msg = "Server khong phan hoi!"; net.close(); return
        if resp.get("status") == "error":
            state = "error"; status_msg = resp.get("msg", "Lỗi!"); net.close(); return
        if resp.get("status") == "start":
            names = resp.get("names", ["P1","P2"])
            result["screen"] = ("GAME_ONLINE", net, 1, names)
 
    # Lấy danh sách phòng khi mở
    threading.Thread(target=fetch_rooms, daemon=True).start()
 
    def draw():
        screen.fill(DARK)
        title = FONT_BIG.render("VAO PHONG", True, YELLOW)
        screen.blit(title, (WIDTH_SCREEN//2 - title.get_width()//2, 80))
 
        screen.blit(FONT_SML.render("Ten cua ban:", True, WHITE), (200, 135))
        screen.blit(FONT_SML.render("Ten phong:",   True, WHITE), (200, 225))
 
        # Input boxes
        n_color = YELLOW if active_box == "name" else GRAY
        r_color = YELLOW if active_box == "room" else GRAY
        pygame.draw.rect(screen, WHITE, name_rect, border_radius=8)
        pygame.draw.rect(screen, n_color, name_rect, 3, border_radius=8)
        pygame.draw.rect(screen, WHITE, room_rect, border_radius=8)
        pygame.draw.rect(screen, r_color, room_rect, 3, border_radius=8)
 
        screen.blit(FONT_MED.render(name_input, True, BLACK), (name_rect.x+10, name_rect.y+8))
        screen.blit(FONT_MED.render(room_input, True, BLACK), (room_rect.x+10, room_rect.y+8))
        if not name_input:
            screen.blit(FONT_MED.render("Nhap ten...", True, GRAY), (name_rect.x+10, name_rect.y+8))
        if not room_input:
            screen.blit(FONT_MED.render("Ten phong...", True, GRAY), (room_rect.x+10, room_rect.y+8))
 
        # Nút REFRESH
        pygame.draw.rect(screen, BLUE, refresh_rect, border_radius=8)
        screen.blit(FONT_SML.render("Tim", True, WHITE), (refresh_rect.x+20, refresh_rect.y+10))
 
        # Danh sách phòng
        screen.blit(FONT_SML.render("Phong chong:", True, GRAY), (200, 405))
        if room_list:
            cols, row_h = 3, 30
            for i, rn in enumerate(room_list[:9]):
                rx = 200 + (i % cols) * 185
                ry = 430 + (i // cols) * row_h
                r_rect = pygame.Rect(rx, ry, 175, 25)
                pygame.draw.rect(screen, (50, 80, 50), r_rect, border_radius=5)
                lbl = FONT_SML.render(rn, True, GREEN)
                screen.blit(lbl, (rx + 6, ry + 3))
        else:
            screen.blit(FONT_SML.render("Chua co phong nao.", True, GRAY), (200, 430))
 
        # Nút VÀO PHÒNG
        btn_color = GREEN if state == "input" else GRAY
        pygame.draw.rect(screen, btn_color, join_rect, border_radius=12)
        lbl = FONT_MED.render("VAO PHONG", True, BLACK)
        screen.blit(lbl, (join_rect.centerx - lbl.get_width()//2,
                           join_rect.centery - lbl.get_height()//2))
 
        # Status
        if status_msg:
            col = RED if state == "error" else (YELLOW if "Đang" in status_msg else WHITE)
            msg_s = FONT_SML.render(status_msg, True, col)
            screen.blit(msg_s, (WIDTH_SCREEN//2 - msg_s.get_width()//2, 525))
 
        # BACK
        pygame.draw.rect(screen, WHITE, back_rect, border_radius=8)
        screen.blit(FONT_SML.render("BACK", True, BLACK), (back_rect.x+18, back_rect.y+5))
 
        pygame.display.update()
 
    while True:
        draw()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if net: net.close()
                return None
 
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back_rect.collidepoint(event.pos):
                    if net: net.close()
                    return "MENU"
 
                if name_rect.collidepoint(event.pos): active_box = "name"
                elif room_rect.collidepoint(event.pos): active_box = "room"
 
                if refresh_rect.collidepoint(event.pos):
                    threading.Thread(target=fetch_rooms, daemon=True).start()
 
                # Click tên phòng trong list -> auto-fill
                if room_list:
                    cols, row_h = 3, 30
                    for i, rn in enumerate(room_list[:9]):
                        rx = 200 + (i % cols) * 185
                        ry = 430 + (i // cols) * row_h
                        if pygame.Rect(rx, ry, 175, 25).collidepoint(event.pos):
                            room_input = rn
 
                if join_rect.collidepoint(event.pos) and state == "input":
                    if not room_input.strip():
                        status_msg = "Vui long nhap ten phong!"; state = "error"
                    else:
                        state = "connecting"
                        status_msg = "Dang ket noi..."
                        threading.Thread(target=do_join, daemon=True).start()
 
            if event.type == pygame.KEYDOWN and state in ("input", "error"):
                state = "input"
                if event.key == pygame.K_TAB:
                    active_box = "room" if active_box == "name" else "name"
                elif event.key == pygame.K_BACKSPACE:
                    if active_box == "name": name_input = name_input[:-1]
                    else: room_input = room_input[:-1]
                elif event.key == pygame.K_RETURN:
                    if active_box == "name": active_box = "room"
                else:
                    ch = event.unicode
                    if ch and ch.isprintable():
                        if active_box == "name" and len(name_input) < 16:
                            name_input += ch
                        elif active_box == "room" and len(room_input) < 16:
                            room_input += ch
 
        if result["screen"]:
            return result["screen"]
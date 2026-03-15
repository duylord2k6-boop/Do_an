import pygame
import threading
from NETWORK import Network
 
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0  )
RED     = (255, 0,   0  )
GREEN   = (0,   200, 0  )
GRAY    = (180, 180, 180)
YELLOW  = (255, 220, 0  )
DARK    = (30,  30,  30 )
WIDTH_SCREEN, HEIGHT_SCREEN = 800, 600
 
 
def run_create_room():
    screen = pygame.display.set_mode((WIDTH_SCREEN, HEIGHT_SCREEN))
    pygame.display.set_caption("TAO PHONG")
    FONT_BIG  = pygame.font.SysFont("arialblack", 32)
    FONT_MED  = pygame.font.SysFont("arialblack", 22)
    FONT_SML  = pygame.font.SysFont("arialblack", 18)
 
    # --- State ---
    state       = "input"   # input | waiting | error
    room_input  = ""
    name_input  = ""
    active_box  = "name"    # which box is focused
    status_msg  = ""
    net         = None
    result      = {"screen": None}
    recv_thread = None
 
    # Rects
    name_rect    = pygame.Rect(200, 230, 400, 45)
    room_rect    = pygame.Rect(200, 320, 400, 45)
    create_rect  = pygame.Rect(250, 410, 300, 55)
    back_rect    = pygame.Rect(10,  560, 120, 32)
 
    def draw():
        screen.fill(DARK)
 
        # Tiêu đề
        title = FONT_BIG.render("TAO PHONG MOI", True, YELLOW)
        screen.blit(title, (WIDTH_SCREEN//2 - title.get_width()//2, 120))
 
        # Label
        screen.blit(FONT_SML.render("Ten cua ban:", True, WHITE), (200, 205))
        screen.blit(FONT_SML.render("Ten phong:",   True, WHITE), (200, 295))
 
        # Input boxes
        n_color = YELLOW if active_box == "name" else GRAY
        r_color = YELLOW if active_box == "room" else GRAY
        pygame.draw.rect(screen, WHITE, name_rect, border_radius=8)
        pygame.draw.rect(screen, n_color, name_rect, 3, border_radius=8)
        pygame.draw.rect(screen, WHITE, room_rect, border_radius=8)
        pygame.draw.rect(screen, r_color, room_rect, 3, border_radius=8)
 
        screen.blit(FONT_MED.render(name_input,  True, BLACK), (name_rect.x+10, name_rect.y+8))
        screen.blit(FONT_MED.render(room_input,  True, BLACK), (room_rect.x+10, room_rect.y+8))
 
        # Placeholder
        if not name_input:
            screen.blit(FONT_MED.render("Nhap ten...", True, GRAY), (name_rect.x+10, name_rect.y+8))
        if not room_input:
            screen.blit(FONT_MED.render("Nhap ten phong...", True, GRAY), (room_rect.x+10, room_rect.y+8))
 
        # Nút TẠO PHÒNG
        btn_color = GREEN if state == "input" else GRAY
        pygame.draw.rect(screen, btn_color, create_rect, border_radius=12)
        label = FONT_MED.render("TAO PHONG", True, BLACK)
        screen.blit(label, (create_rect.centerx - label.get_width()//2,
                             create_rect.centery - label.get_height()//2))
 
        # Status
        if status_msg:
            col = RED if state == "error" else (YELLOW if state == "waiting" else WHITE)
            msg_surf = FONT_SML.render(status_msg, True, col)
            screen.blit(msg_surf, (WIDTH_SCREEN//2 - msg_surf.get_width()//2, 490))
 
        # BACK
        pygame.draw.rect(screen, WHITE, back_rect, border_radius=8)
        screen.blit(FONT_SML.render("BACK", True, BLACK), (back_rect.x+18, back_rect.y+5))
 
        pygame.display.update()
 
    def do_connect():
        nonlocal net, state, status_msg
        net = Network()
        if not net.connect():
            state = "error"
            status_msg = "Khong the ket noi server!"
            return
        net.send({"action": "create", "room_id": room_input.strip(), "name": name_input.strip() or "Player1"})
        resp = net.recv()
        if not resp:
            state = "error"; status_msg = "Server Khong phan hoi!"; return
        if resp.get("status") == "error":
            state = "error"; status_msg = resp.get("msg", "Lỗi!")
            net.close(); return
        # Waiting
        state = "waiting"
        status_msg = "Doi doi thu vao phong..."
        # Chờ đối thủ (blocking trong thread)
        resp2 = net.recv()
        if not resp2:
            state = "error"; status_msg = "Ket noi bi mat!"
            net.close(); return
        if resp2.get("status") == "start":
            names = resp2.get("names", ["P1","P2"])
            result["screen"] = ("GAME_ONLINE", net, 0, names)
 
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
                if create_rect.collidepoint(event.pos) and state == "input":
                    if not room_input.strip():
                        status_msg = "Nhap ten phong!"; state = "error"
                    else:
                        state = "connecting"
                        status_msg = "Dang ket noi server..."
                        t = threading.Thread(target=do_connect, daemon=True)
                        t.start()
 
            if event.type == pygame.KEYDOWN and state == "input":
                if event.key == pygame.K_TAB:
                    active_box = "room" if active_box == "name" else "name"
                elif event.key == pygame.K_BACKSPACE:
                    if active_box == "name": name_input = name_input[:-1]
                    else: room_input = room_input[:-1]
                elif event.key == pygame.K_RETURN:
                    active_box = "room" if active_box == "name" else "room"
                else:
                    ch = event.unicode
                    if ch and ch.isprintable():
                        if active_box == "name" and len(name_input) < 16:
                            name_input += ch
                        elif active_box == "room" and len(room_input) < 16:
                            room_input += ch
 
        # Chuyển sang GAME khi có kết quả
        if result["screen"]:
            return result["screen"]
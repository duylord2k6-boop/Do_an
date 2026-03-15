import pygame
import threading
 
WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0  )
RED    = (220, 50,  50 )
GREEN  = (0,   200, 0  )
BLUE   = (80,  140, 255)
YELLOW = (255, 220, 0  )
DARK   = (30,  30,  30 )
GRID_C = (60,  60,  60 )
X_COL  = (220, 80,  80 )
O_COL  = (80,  140, 255)
 
WIDTH_SCREEN, HEIGHT_SCREEN = 800, 600
BOARD_SIZE = 15
CELL = 36
BOARD_PX = BOARD_SIZE * CELL   # 540
BOARD_X = 10
BOARD_Y = 30
PANEL_X = BOARD_X + BOARD_PX + 15   # 565
line_width = 3
 
 
def run_game(net=None, player_index=0, names=None):
    """
    net           : Network object (None = chế độ offline 2 người)
    player_index  : 0 = X (đi trước), 1 = O
    names         : ["TênX", "TênO"]
    """
    online = net is not None
    if names is None:
        names = ["Player X", "Player O"]
 
    screen = pygame.display.set_mode((WIDTH_SCREEN, HEIGHT_SCREEN))
    pygame.display.set_caption("CỜ CARO ONLINE" if online else "CỜ CARO")
    FONT_MED = pygame.font.SysFont("arialblack", 20)
    FONT_SML = pygame.font.SysFont("arialblack", 16)
    FONT_BIG = pygame.font.SysFont("arialblack", 26)
 
    board     = [[0]*BOARD_SIZE for _ in range(BOARD_SIZE)]
    turn      = 0        # 0=X, 1=O
    winner    = 0        # 0=none, 1=X wins, 2=O wins, 3=draw
    game_over = False
    last_move = None
    status_msg = ""
    incoming   = {"msg": None}
 
    def recv_loop():
        while online and net.connected:
            msg = net.recv()
            if msg is None:
                incoming["msg"] = {"status": "opponent_left"}
                return
            incoming["msg"] = msg
 
    if online:
        threading.Thread(target=recv_loop, daemon=True).start()
 
    again_rect = pygame.Rect(PANEL_X, 370, 215, 45)
    quit_rect  = pygame.Rect(PANEL_X, 430, 215, 45)
 
    def cell_to_px(cx, cy):
        return (BOARD_X + cx * CELL + CELL//2, BOARD_Y + cy * CELL + CELL//2)
 
    def px_to_cell(mx, my):
        cx = (mx - BOARD_X) // CELL
        cy = (my - BOARD_Y) // CELL
        if 0 <= cx < BOARD_SIZE and 0 <= cy < BOARD_SIZE:
            return cx, cy
        return None, None
 
    def check_winner_local(brd, lx, ly, val):
        dirs = [(1,0),(0,1),(1,1),(1,-1)]
        for dx, dy in dirs:
            cnt = 1
            for sign in [1,-1]:
                nx, ny = lx+sign*dx, ly+sign*dy
                while 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and brd[nx][ny] == val:
                    cnt += 1; nx += sign*dx; ny += sign*dy
            if cnt >= 5: return val
        return 0
 
    def draw():
        screen.fill(DARK)
 
        # Vẽ bảng
        for i in range(BOARD_SIZE+1):
            x = BOARD_X + i*CELL
            y = BOARD_Y + i*CELL
            pygame.draw.line(screen, GRID_C, (x, BOARD_Y), (x, BOARD_Y+BOARD_PX), 1)
            pygame.draw.line(screen, GRID_C, (BOARD_X, y), (BOARD_X+BOARD_PX, y), 1)
 
        # Viền bảng
        pygame.draw.rect(screen, WHITE, (BOARD_X, BOARD_Y, BOARD_PX, BOARD_PX), 2)
 
        # Vẽ quân
        for cx in range(BOARD_SIZE):
            for cy in range(BOARD_SIZE):
                px, py = cell_to_px(cx, cy)
                val = board[cx][cy]
                if val == 1:
                    # X
                    s = CELL//2 - 4
                    pygame.draw.line(screen, X_COL, (px-s, py-s), (px+s, py+s), line_width)
                    pygame.draw.line(screen, X_COL, (px-s, py+s), (px+s, py-s), line_width)
                elif val == 2:
                    # O
                    pygame.draw.circle(screen, O_COL, (px, py), CELL//2-5, line_width)
 
        # Highlight nước cuối
        if last_move:
            lx, ly = last_move
            px, py = cell_to_px(lx, ly)
            pygame.draw.circle(screen, YELLOW, (px, py), 5)
 
        # Panel bên phải
        # Tiêu đề
        title = FONT_BIG.render("CO CARO", True, YELLOW)
        screen.blit(title, (PANEL_X + 107 - title.get_width()//2, 40))
 
        # Tên người chơi
        x_lbl = FONT_MED.render(f"{names[0]}", True, X_COL if turn==0 else WHITE)
        o_lbl = FONT_MED.render(f"{names[1]}", True, O_COL if turn==1 else WHITE)
        screen.blit(x_lbl, (PANEL_X, 100))
        screen.blit(o_lbl, (PANEL_X, 135))
 
        # Lượt đi
        if not game_over:
            who = names[turn]
            if online:
                my_turn = (turn == player_index)
                turn_lbl = FONT_MED.render("Luot cua bn!" if my_turn else f"Doi {who}...", True,
                                            GREEN if my_turn else GRAY_COLOR())
            else:
                turn_lbl = FONT_MED.render(f"Lượt: {who}", True, YELLOW)
            screen.blit(turn_lbl, (PANEL_X, 185))
 
        # Kết quả
        if game_over:
            if winner == 3:
                res = FONT_BIG.render("HOA!", True, YELLOW)
            else:
                w_name = names[winner-1]
                res = FONT_BIG.render(f"{w_name} WIN!", True, GREEN)
            screen.blit(res, (PANEL_X + 107 - res.get_width()//2, 240))
 
            pygame.draw.rect(screen, (50,150,50), again_rect, border_radius=10)
            ag = FONT_MED.render("Choi lai", True, WHITE)
            screen.blit(ag, (again_rect.centerx - ag.get_width()//2,
                              again_rect.centery - ag.get_height()//2))
 
            pygame.draw.rect(screen, (150,50,50), quit_rect, border_radius=10)
            qt = FONT_MED.render("Thoat", True, WHITE)
            screen.blit(qt, (quit_rect.centerx - qt.get_width()//2,
                              quit_rect.centery - qt.get_height()//2))
 
        # Status msg
        if status_msg:
            sm = FONT_SML.render(status_msg, True, RED)
            screen.blit(sm, (PANEL_X, 290))
 
        pygame.display.update()
 
    def GRAY_COLOR(): return (160,160,160)
 
    def make_move(cx, cy):
        nonlocal turn, winner, game_over, last_move
        if board[cx][cy] != 0: return
        val = turn + 1
        board[cx][cy] = val
        last_move = (cx, cy)
        w = check_winner_local(board, cx, cy, val)
        draw_check = all(board[i][j] != 0 for i in range(BOARD_SIZE) for j in range(BOARD_SIZE))
        if w:
            winner = w; game_over = True
        elif draw_check:
            winner = 3; game_over = True
        else:
            turn = 1 - turn
 
    def reset_board():
        nonlocal board, turn, winner, game_over, last_move, status_msg
        board     = [[0]*BOARD_SIZE for _ in range(BOARD_SIZE)]
        turn      = 0
        winner    = 0
        game_over = False
        last_move = None
        status_msg = ""
 
    clock = pygame.time.Clock()
 
    while True:
        clock.tick(30)
        draw()
 
        # Xử lý tin nhắn từ server
        if online and incoming["msg"]:
            msg = incoming["msg"]
            incoming["msg"] = None
 
            if msg.get("status") == "opponent_left":
                status_msg = "Doi thu da thoat!"
                game_over = True
 
            elif msg.get("action") == "move":
                x, y, p = msg["x"], msg["y"], msg["player"]
                val = p + 1
                board[x][y] = val
                last_move = (x, y)
                w = msg.get("winner", 0)
                is_draw = msg.get("draw", False)
                if w:
                    winner = w; game_over = True
                elif is_draw:
                    winner = 3; game_over = True
                else:
                    turn = 1 - p  # bây giờ đến lượt người kia
 
            elif msg.get("action") == "reset":
                reset_board()
 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if online: net.send({"action": "quit"}); net.close()
                return None
 
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
 
                if not game_over:
                    cx, cy = px_to_cell(mx, my)
                    if cx is not None:
                        if online:
                            if turn == player_index:
                                net.send({"action": "move", "x": cx, "y": cy})
                        else:
                            make_move(cx, cy)
                else:
                    if again_rect.collidepoint(event.pos):
                        if online:
                            net.send({"action": "reset"})
                        else:
                            reset_board()
                    if quit_rect.collidepoint(event.pos):
                        if online: net.send({"action": "quit"}); net.close()
                        return "MENU"
 
 
if __name__ == "__main__":
    pygame.init()
    run_game()
    pygame.quit()
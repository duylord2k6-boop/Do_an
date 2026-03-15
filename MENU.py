import pygame
 
WHITE   = (255, 255, 255)
BLACK   = (0,   0,   0  )
YELLOW  = (255, 220, 0  )
DARK    = (30,  30,  30 )
GREEN   = (0,   200, 0  )
GRAY    = (100, 100, 100)
WIDTH_SCREEN, HEIGHT_SCREEN = 800, 600
line_width = 15
width_button  = 260
height_button = 55
button_x = (WIDTH_SCREEN // 2) - (width_button // 2)
button_y = 160
 
BUTTONS = [
    ("CHOI NHANH",  "GAME",        (50, 160, 50)),
    ("TAO PHONG",     "CREATE_ROOM", (50, 100, 180)),
    ("VAO PHONG",     "FILL_ROOM",   (80, 50,  160)),
    ("QUIT",         None,          (160, 50, 50)),
]
 
def run_menu():
    screen = pygame.display.set_mode((WIDTH_SCREEN, HEIGHT_SCREEN))
    pygame.display.set_caption("CỜ CARO ONLINE")
    FONT_TITLE = pygame.font.SysFont("arialblack", 46)
    FONT_SUB   = pygame.font.SysFont("arialblack", 16)
    FONT_BTN   = pygame.font.SysFont("arialblack", 24)
 
    rects = []
    for i in range(len(BUTTONS)):
        rects.append(pygame.Rect(button_x, button_y + i * 80, width_button, height_button))
 
    hovered = -1
 
    def draw():
        screen.fill(DARK)
 
        # Tiêu đề
        title = FONT_TITLE.render("CO CARO", True, YELLOW)
        screen.blit(title, (WIDTH_SCREEN//2 - title.get_width()//2, 60))
        sub = FONT_SUB.render("ONLINE MULTIPLAYER", True, GRAY)
        screen.blit(sub, (WIDTH_SCREEN//2 - sub.get_width()//2, 118))
 
        for i, (label, _, color) in enumerate(BUTTONS):
            r = rects[i]
            c = tuple(min(255, v + 40) for v in color) if hovered == i else color
            pygame.draw.rect(screen, c, r, border_radius=14)
            pygame.draw.rect(screen, WHITE, r, 2, border_radius=14)
            lbl = FONT_BTN.render(label, True, WHITE)
            screen.blit(lbl, (r.centerx - lbl.get_width()//2,
                               r.centery - lbl.get_height()//2))
 
        pygame.display.update()
 
    while True:
        mx, my = pygame.mouse.get_pos()
        hovered = next((i for i, r in enumerate(rects) if r.collidepoint(mx, my)), -1)
        draw()
 
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(event.pos):
                        return BUTTONS[i][1]
 
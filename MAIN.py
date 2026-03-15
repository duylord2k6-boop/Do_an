import pygame
from MENU import run_menu
from CREATE_ROOM import run_create_room
from FILL_ROOM import run_fill_room
from GAME import run_game
 
pygame.init()
 
current_screen = "MENU"
 
while current_screen is not None:
    if current_screen == "MENU":
        current_screen = run_menu()
    elif current_screen == "CREATE_ROOM":
        current_screen = run_create_room()
    elif current_screen == "FILL_ROOM":
        current_screen = run_fill_room()
    elif current_screen == "GAME":
        current_screen = run_game()   # offline mode
    elif isinstance(current_screen, tuple) and current_screen[0] == "GAME_ONLINE":
        _, net, player_index, names = current_screen
        current_screen = run_game(net=net, player_index=player_index, names=names)
 
pygame.quit()
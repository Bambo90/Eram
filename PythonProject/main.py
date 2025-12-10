import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import pygame
from menu import Menu
from game import Game
import ctypes



ctypes.windll.user32.SetProcessDPIAware()

def main():
    print("main() gestartet")
    pygame.init()
    pygame.font.init()
    info = pygame.display.Info()
    screen = pygame.display.set_mode((info.current_w, info.current_h), pygame.NOFRAME)
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h

    try:
        font = pygame.font.SysFont(None, 36)
        print("Font erzeugt!")
    except Exception as e:
        print("Fehler bei Font:", e)

    try:
        menu = Menu(screen, width, height)
        action = menu.main_menu()

        while action != "quit":
            print("DEBUG: Menü wurde zurückgegeben!")
            print(f"Aktionswahl: {action}")
            if action == "einzelspieler":
                from game import Game
                game = Game(screen)
                game.run()


            elif action == "host":

                from network.server import start_server
                from game import Game
                from multiplayer_manager import MultiplayerClient
                import threading
                # Server starten
                threading.Thread(target=start_server, daemon=True).start()
                print("[HOST] Server gestartet...")
                # Eigene Instanz als Host-Client starten
                game = Game(screen)
                game.multiplayer = MultiplayerClient(game)
                game.run()



            elif action == "join":

                from game import Game
                from multiplayer_manager import MultiplayerClient
                game = Game(screen, is_client=True)
                game.multiplayer = MultiplayerClient(game)
                game.run()

            action = menu.main_menu()
    except Exception as e:
        import traceback
        print(f"Fehler aufgetreten: {e}")
        traceback.print_exc()
    finally:
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    main()



import pygame
from constants import *
from config_manager import load_config, save_config


class Menu:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height

        # Config und Lautstärke initialisieren
        self.config = load_config()
        self.volume = self.config.get("volume", 0.5)  # Standardwert falls nicht vorhanden
        self.last_volume = self.volume

        # Schriftarten initialisieren
        self.font_large = pygame.font.SysFont("Arial", 72, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 36)
        self.clock = pygame.time.Clock()
        self.button_hover = None
        # Kamera scroll geschwindigkeit dies das
        self.scroll_speed = self.config.get("scroll_speed", 50)  # Standard 50
        self.last_scroll_speed = self.scroll_speed

        # Lautstärke sofort anwenden
        self.apply_volume()

    def apply_volume(self):
        """Wendet die aktuelle Lautstärke auf alle Sounds an"""
        try:
            from assets.sounds import set_global_volume
            set_global_volume(self.volume)
        except Exception as e:
            print(f"Fehler beim Setzen der Lautstärke: {e}")

    def draw_button(self, text, y_pos, active=False):
        color = WHITE if not active else RED
        # Hover-Effekt
        if self.button_hover == text:
            color = (200, 200, 200) if not active else (255, 100, 100)
        text_surf = self.font_small.render(text, True, color)
        rect = text_surf.get_rect(center=(self.width // 2, y_pos))
        self.screen.blit(text_surf, rect)
        return rect

    def main_menu(self):
        print("Hauptmenü gestartet")
        while True:
            self.screen.fill(BLACK)
            pygame.draw.rect(self.screen, (20, 20, 20),
                             (self.width // 2 - 150, self.height // 4 - 50, 300, 350), 2)

            title = self.font_large.render("ERAM", True, WHITE)
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 4))

            button_names = ["Einzelspieler", "Multiplayer (Host)", "Multiplayer (Join)", "Optionen", "Beenden"]
            buttons = []
            for i, name in enumerate(button_names):
                btn = self.draw_button(name, self.height // 2 + i * 60)
                buttons.append((name, btn))

            self.button_hover = None
            mouse_pos = pygame.mouse.get_pos()
            for name, btn in buttons:
                if btn.collidepoint(mouse_pos):
                    self.button_hover = name

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.MOUSEBUTTONDOWN:
                    for name, btn in buttons:
                        if btn.collidepoint(mouse_pos):
                            if name == "Einzelspieler":
                                return "einzelspieler"
                            elif name == "Multiplayer (Host)":
                                return "host"
                            elif name == "Multiplayer (Join)":
                                return "join"
                            elif name == "Beenden":
                                return "quit"
                            elif name == "Optionen":
                                self.options_menu()

            pygame.display.flip()
            self.clock.tick(60)

    def options_menu(self):
        self.volume = self.last_volume  # Wiederherstellen des letzten Werts

        while True:
            self.screen.fill(BLACK)

            # Titel mit Unterstrich
            title = self.font_large.render("OPTIONEN", True, WHITE)
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 50))
            pygame.draw.line(self.screen, WHITE,
                             (self.width // 2 - 100, 120), (self.width // 2 + 100, 120), 2)

            # Lautstärke-Anzeige
            vol_text = self.font_small.render(f"Lautstärke: {int(self.volume * 100)}%", True, WHITE)
            self.screen.blit(vol_text, (self.width // 2 - vol_text.get_width() // 2, 180))

            # Slider für Lautstärke
            pygame.draw.rect(self.screen, (50, 50, 50), (self.width // 2 - 100, 220, 200, 10))
            pygame.draw.rect(self.screen, (200, 200, 200), (self.width // 2 - 100, 220, int(self.volume * 200), 10))
            pygame.draw.circle(self.screen, RED, (self.width // 2 - 100 + int(self.volume * 200), 225), 10)

            # Kamera-Scrollspeed-Anzeige
            scroll_text = self.font_small.render(f"Kamera-Scrollspeed: {int(self.scroll_speed)}", True, WHITE)
            self.screen.blit(scroll_text, (self.width // 2 - scroll_text.get_width() // 2, 270))

            # Slider für Kamera-Scrollspeed (zwischen 10 und 100)
            pygame.draw.rect(self.screen, (50, 50, 50), (self.width // 2 - 100, 310, 200, 10))
            fill_width = int((self.scroll_speed - 10) / 90 * 200)
            pygame.draw.rect(self.screen, (100, 180, 255), (self.width // 2 - 100, 310, fill_width, 10))
            pygame.draw.circle(self.screen, RED, (self.width // 2 - 100 + fill_width, 315), 10)

            # Zurück-Button
            back_btn = self.draw_button("Zurück", self.height - 100)
            pygame.draw.rect(self.screen, WHITE,
                             (back_btn.x - 10, back_btn.y - 10,
                              back_btn.width + 20, back_btn.height + 20), 2)

            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"

                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    if back_btn.collidepoint(mouse_pos):
                        self.last_volume = self.volume
                        self.last_scroll_speed = self.scroll_speed
                        self.config["volume"] = self.volume
                        self.config["scroll_speed"] = self.scroll_speed
                        save_config(self.config)
                        self.apply_volume()
                        return

                    # Lautstärke-Slider
                    if 210 <= mouse_pos[1] <= 230:
                        new_vol = (mouse_pos[0] - (self.width // 2 - 100)) / 200
                        self.volume = max(0.0, min(1.0, new_vol))
                        self.apply_volume()

                    # Kamera-Scrollspeed-Slider
                    if 300 <= mouse_pos[1] <= 320:
                        scroll_pos = (mouse_pos[0] - (self.width // 2 - 100)) / 200
                        self.scroll_speed = int(max(10, min(100, 10 + scroll_pos * 90)))

            self.clock.tick(60)
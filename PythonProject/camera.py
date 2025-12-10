import ctypes
from ctypes import wintypes
import config_manager

class Camera:
    def __init__(self, screen_width, screen_height, world_width, world_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.world_width = world_width
        self.world_height = world_height
        self.x = 0
        self.y = 0
        # Wert aus der config holen und speichern
        self.scroll_speed = config_manager.load_config().get("scroll_speed", 50)


    def update(self):
        pt = wintypes.POINT()
        ctypes.windll.user32.GetCursorPos(ctypes.byref(pt))
        mouse_x, mouse_y = pt.x, pt.y

        screen_width = self.screen_width
        screen_height = self.screen_height

        edge_margin = 30
        if mouse_x <= edge_margin:
            self.x -= self.scroll_speed
        elif mouse_x >= screen_width - edge_margin:
            self.x += self.scroll_speed

        if mouse_y <= edge_margin:
            self.y -= self.scroll_speed
        elif mouse_y >= screen_height - edge_margin:
            self.y += self.scroll_speed

        self.x = max(0, min(self.x, self.world_width - self.screen_width))
        self.y = max(0, min(self.y, self.world_height - self.screen_height))

    def apply(self, rect):
        """Gibt das verschobene Rect für die Darstellung zurück"""
        return rect.move(-self.x, -self.y)

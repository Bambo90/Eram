import pygame
import os
from collision_mask import CollisionMask


class Map:
    def __init__(self, width, height):
        self.update_size(width, height)
        map_path = os.path.join("assets", "images", "ERAM_Map_V2.png")

        # 1. Collision Mask laden
        self.collision_mask = CollisionMask(map_path)

        # 2. Grafik sicher laden (in Stücke schneiden)
        temp_surface = pygame.image.load(map_path)

        self.chunks = []
        chunk_width = 2000  # Wir zerteilen die Map in 2000px breite Streifen

        for x in range(0, self.frame_width, chunk_width):
            current_width = min(chunk_width, self.frame_width - x)
            rect = pygame.Rect(x, 0, current_width, self.frame_height)
            # Das wichtige .convert() passiert jetzt pro kleinem Stück
            chunk = temp_surface.subsurface(rect).convert()
            self.chunks.append((x, chunk))

        del temp_surface  # Speicher vom großen Bild freigeben

    def update_size(self, window_width, window_height):
        self.width = window_width
        self.height = window_height
        self.frame_width = 10000
        self.frame_height = 2760
        self.frame_left = 0
        self.frame_top = 0

    def draw(self, screen, camera=None):
        for x_offset, chunk in self.chunks:
            draw_x = x_offset
            draw_y = self.frame_top

            if camera:
                draw_x -= camera.x
                draw_y -= camera.y

            # Nur zeichnen, wenn sichtbar (Performance!)
            if draw_x + chunk.get_width() > 0 and draw_x < screen.get_width():
                screen.blit(chunk, (draw_x, draw_y))

    def is_walkable(self, rect):
        mx = rect.centerx - self.frame_left
        my = rect.centery - self.frame_top
        walkable, slow_tile = self.collision_mask.is_walkable(mx, my)
        return (walkable, slow_tile)

    def is_within_bounds(self, x, y):
        return (self.frame_left <= x < self.frame_left + self.frame_width and
                self.frame_top <= y < self.frame_top + self.frame_height)
import pygame
from constants import *

class Projectile:
    def __init__(self, x, y, direction, damage, speed, size=10, shooter=None, game_map=None, max_range=1000, spray=0):
        self.x = x
        self.y = y
        self.direction = direction  # (dx, dy) normalisiert
        self.damage = damage
        self.speed = speed
        self.width = size
        self.height = size
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        self.shooter = shooter
        self.frames_alive = 0
        self.game_map = game_map  # Kannst du auch None lassen, wenn nicht gebraucht
        self.max_range = max_range           # NEU!
        self.spray = spray                   # NEU!
        self.distance_travelled = 0          # NEU!

    def update(self, delta_time):
        dx = self.direction[0] * self.speed * delta_time
        dy = self.direction[1] * self.speed * delta_time
        self.x += dx
        self.y += dy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        self.frames_alive += 1
        self.distance_travelled += (dx**2 + dy**2) ** 0.5  # Strecke addieren

    def is_out_of_frame(self):
        if self.game_map is None:
            return False  # Falls du die Map nicht benutzt
        return (self.x < self.game_map.frame_left or
                self.x > self.game_map.frame_left + self.game_map.frame_width or
                self.y < self.game_map.frame_top or
                self.y > self.game_map.frame_top + self.game_map.frame_height)

    def draw(self, screen, camera):
        rect = camera.apply(self.rect)
        pygame.draw.rect(screen, RED, rect)

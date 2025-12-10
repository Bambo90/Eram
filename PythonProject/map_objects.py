import pygame
import os

def find_colored_areas(image_path, target_colors, min_box_size=3):
    """
    Findet für jede gegebene Farbe alle zusammenhängenden Bereiche (Bounding Boxes) in einer PNG.
    target_colors: Dict mit {'name': (r,g,b)}
    min_box_size: Kleinste Größe für ein Objekt, um Pixel-Rauschen zu vermeiden.
    Rückgabe: Dict mit Listen von Bounding Boxes je Farbname.
    """
    # pygame.init() und pygame.quit() ENTFERNT!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    visited = [[False] * h for _ in range(w)]
    results = {name: [] for name in target_colors}

    for x in range(w):
        for y in range(h):
            if visited[x][y]:
                continue
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            for name, target in target_colors.items():
                if color == target:
                    # Flood Fill/Scan diesen Bereich
                    box = flood_fill(img, pixel_array, x, y, color, visited)
                    # Nur große Objekte zählen (min_box_size)
                    if box and (box[2]-box[0] >= min_box_size and box[3]-box[1] >= min_box_size):
                        results[name].append(box)
    return results


def flood_fill(img, pixel_array, start_x, start_y, color, visited_set, max_pixels=10000):
    w, h = img.get_size()
    min_x, max_x = start_x, start_x
    min_y, max_y = start_y, start_y
    stack = [(start_x, start_y)]
    filled = 0

    while stack:
        x, y = stack.pop()
        if not (0 <= x < w and 0 <= y < h):
            continue
        if (x, y) in visited_set:
            continue
        curr_color = img.unmap_rgb(pixel_array[x][y])[:3]
        if curr_color != color:
            continue

        visited_set.add((x, y))
        min_x = min(min_x, x)
        max_x = max(max_x, x)
        min_y = min(min_y, y)
        max_y = max(max_y, y)
        filled += 1

        if filled > max_pixels:
            return None

        stack.extend([(x+1, y), (x-1, y), (x, y+1), (x, y-1)])

    return (min_x, min_y, max_x, max_y)




def print_unique_colors(image_path):
    """
    Gibt alle eindeutigen RGB-Farben der Map aus.
    """
    # pygame.init() und pygame.quit() ENTFERNT!
    # pygame.display.set_mode((1, 1)) ENTFERNT!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    color_set = set()
    for x in range(w):
        for y in range(h):
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            color_set.add(color)
    print("Alle in der Map gefundenen RGB-Farben:")
    for c in sorted(color_set):
        print(c)

def color_match(c, ref, tol):
    """Vergleicht zwei Farben mit Toleranz."""
    return all(abs(int(a) - int(b)) <= t for a, b, t in zip(c, ref, tol))

COLOR_RANGES = {
    'no_go':         {'ref': (0, 0, 0),         'tol': (10, 10, 10)},       # Wände
    'walkable':      {'ref': (128, 128, 128),   'tol': (10, 10, 10)},       # Hauptlaufbereich
    'nexus_left':    {'ref': (245, 155, 20),    'tol': (10, 10, 10)},       # Linkes Hauptgebäude (orange)
    'nexus_right':   {'ref': (50, 100, 200),    'tol': (10, 10, 10)},       # Rechtes Hauptgebäude (blau)
    'tower_left':    {'ref': (100, 0, 0),       'tol': (10, 10, 10)},       # Linke Tower (rot)
    'tower_right':   {'ref': (20, 150, 170),    'tol': (10, 10, 10)},       # Rechte Tower (türkis)
    'barrier_left':  {'ref': (25, 70, 0),       'tol': (0, 0, 0)},          # Linke Barriere (dunkelgrün)
    'barrier_right': {'ref': (25, 75, 1),       'tol': (0, 0, 0)}           # Rechte Barriere (grün)
}

def find_all_objects_with_tolerance(image_path, color_ranges=COLOR_RANGES, min_box_size=3):
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    visited_set = set()
    results = {name: [] for name in color_ranges}

    for x in range(w):
        for y in range(h):
            if (x, y) in visited_set:
                continue
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            matched = False
            for name, data in color_ranges.items():
                if color == data['ref']:
                    # Begrenze Flood-Fill-Menge für große Flächen wie walkable
                    pixel_limit = 1000 if name == "walkable" else 10000
                    box = flood_fill(img, pixel_array, x, y, color, visited_set, max_pixels=pixel_limit)

                    if box:
                        width = box[2] - box[0]
                        height = box[3] - box[1]
                        if width >= min_box_size and height >= min_box_size:
                            results[name].append(box)
                    matched = True
                    break
            if not matched:
                visited_set.add((x, y))  # <- verhindere endlose Checks für irrelevante Farben

    return results


def generate_entities_from_boxes(boxes):
    """
    Erzeugt Entity-Dictionaries aus den Bounding Boxes.
    Rückgabe: Dict {kategorie: [entity-dict, ...]}
    """
    entities = {}
    for key, boxlist in boxes.items():
        entities[key] = []
        for box in boxlist:
            min_x, min_y, max_x, max_y = box
            entity = {
                "type": key,
                "rect": (min_x, min_y, max_x-min_x, max_y-min_y),
                "center": ((min_x+max_x)//2, (min_y+max_y)//2),
                "bbox": box
            }
            entities[key].append(entity)
    return entities
from projectile import Projectile

class Tower:
    def __init__(self, pos, team, attack_range=300, cooldown=1.5):
        self.image = pygame.Surface((50, 80), pygame.SRCALPHA)
        color = (100, 0, 0) if team == "red" else (20, 150, 170)
        pygame.draw.rect(self.image, color, self.image.get_rect(), border_radius=8)
        self.rect = self.image.get_rect(center=pos)
        self.team = team
        self.attack_range = attack_range
        self.cooldown = cooldown
        self.last_shot = 0
        self.target = None

    def update(self, current_time, enemies, projectiles):
        if current_time - self.last_shot < self.cooldown:
            return
        for enemy in enemies:
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            distance = (dx**2 + dy**2)**0.5
            if distance < self.attack_range:
                #direction = pygame.math.Vector2(dx, dy).normalize()
                #proj = Projectile(self.rect.center, direction, "bullet", damage=10, speed=6)
                #projectiles.append(proj)
                self.last_shot = current_time
                break

    def draw(self, surface, camera_offset):
        surface.blit(self.image, (self.rect.x - camera_offset[0], self.rect.y - camera_offset[1]))

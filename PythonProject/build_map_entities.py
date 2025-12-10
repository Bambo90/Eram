import json
import pygame
from PIL import Image
from map_objects import find_all_objects_with_tolerance, generate_entities_from_boxes
from map_objects import Tower

# Tower automatisch aus Mapfarbe erkennen
def build_towers_from_map(map_path):
    image = Image.open(map_path).convert("RGB")
    pixels = image.load()
    width, height = image.size

    # Markerfarben für Tower
    tower_colors = [(100, 0, 0), (20, 150, 170)]  # rot = Team1, blau = Team2
    tower_positions = {color: [] for color in tower_colors}

    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            if pixel in tower_colors:
                tower_positions[pixel].append((x, y))

    def cluster_positions(positions, max_dist=20):
        import math
        clusters = []
        for pos in positions:
            matched = False
            for cluster in clusters:
                if any(math.dist(pos, pt) < max_dist for pt in cluster):
                    cluster.append(pos)
                    matched = True
                    break
            if not matched:
                clusters.append([pos])
        return [tuple(map(int, map(round, map(lambda x: sum(x)/len(x), zip(*cluster))))) for cluster in clusters]

    tower_centers = []
    for color, positions in tower_positions.items():
        team = "red" if color == (100, 0, 0) else "blue"
        for pos in cluster_positions(positions):
            tower_centers.append(Tower(pos, team))

    return tower_centers

if __name__ == "__main__":
    pygame.init()
    pygame.display.set_mode((1, 1))  # notwendig für Surface-basierte Operationen

    try:
        print("Teste find_all_objects_with_tolerance...")
        boxes = find_all_objects_with_tolerance("assets/images/ERAM_Map_V2.png")

        total_boxes = sum(len(b) for b in boxes.values())
        print("Gefundene Kategorien:", list(boxes.keys()))
        print("Gesamtzahl gefundener Boxen:", total_boxes)

        with open("assets/entities_cache.json", "w") as f:
            json.dump(generate_entities_from_boxes(boxes), f)
        print("✅ Map-Entities wurden gespeichert.")
    except Exception as e:
        print("❌ Fehler in find_all_objects_with_tolerance:", e)


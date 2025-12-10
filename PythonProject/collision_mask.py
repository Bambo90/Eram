import pygame


class CollisionMask:
    def __init__(self, filepath):
        # Das Bild wird geladen und konvertiert
        self.mask_image = pygame.image.load(filepath).convert()
        # Ein PixelArray erlaubt extrem schnellen Zugriff auf einzelne Pixel
        self.mask_pixels = pygame.PixelArray(self.mask_image)

    def is_walkable(self, x, y):
        # Farbcodes definieren
        WALKABLE = (128, 128, 128)
        SLOW_GREEN = [
            (25, 70, 0),  # #194600
            (25, 75, 1)  # #194b01
        ]
        NOT_WALKABLE = [
            (0, 0, 0),  # #000000
            (100, 0, 0),  # #640000
            (50, 100, 200),  # #3264c8
            (245, 155, 20),  # #f59b14
            (20, 150, 170)  # #1496aa
        ]

        # Prüfen, ob die Koordinaten überhaupt im Bild liegen
        if 0 <= x < self.mask_image.get_width() and 0 <= y < self.mask_image.get_height():
            # Wir holen uns die Farbe an der Stelle x, y
            try:
                color = self.mask_image.unmap_rgb(self.mask_pixels[x][y])
                rgb = (color.r, color.g, color.b)

                # HIER WAR DER FEHLER: Das print() muss weg!
                # print(f"Maske an ({x},{y}):", rgb)

                if rgb in NOT_WALKABLE:
                    return (False, False)  # Nicht begehbar

                if rgb in SLOW_GREEN:
                    return (True, True)  # Begehbar, aber langsam

                if rgb == WALKABLE:
                    return (True, False)  # Normal begehbar

                return (False, False)  # Alles andere NICHT begehbar
            except Exception:
                # Falls irgendwas beim Pixel-Zugriff schiefgeht, blockieren wir lieber
                return (False, False)

        return (False, False)
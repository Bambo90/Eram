def print_unique_colors(image_path):
    """
    Gibt alle eindeutigen RGB-Farben der Map aus.
    """
    import pygame
    pygame.init()
    pygame.display.set_mode((1, 1))  # Fake-Display für Bildoperationen nötig!
    img = pygame.image.load(image_path).convert()
    w, h = img.get_size()
    pixel_array = pygame.PixelArray(img)
    color_set = set()
    for x in range(w):
        for y in range(h):
            color = img.unmap_rgb(pixel_array[x][y])[:3]
            color_set.add(color)
    pygame.quit()
    print("Alle in der Map gefundenen RGB-Farben:")
    for c in sorted(color_set):
        print(c)
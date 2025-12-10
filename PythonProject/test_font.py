import pygame

pygame.init()
pygame.font.init()
screen = pygame.display.set_mode((800, 600))
print("Init:", pygame.get_init())
print("Display:", pygame.display.get_init())
print("Font:", pygame.font.get_init())

try:
    font = pygame.font.SysFont(None, 36)
    print("Font erzeugt!", font)
except Exception as e:
    print("Font-Fehler:", e)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((20, 20, 20))
    pygame.display.flip()
pygame.quit()

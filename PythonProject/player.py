import pygame
from constants import COLORS, SIZES
from assets.sounds import weapon_sounds
from projectile import Projectile
from weapons import pistol

class Player:
    def __init__(self, x, y, name, game_map, color):
        self.x = x
        self.y = y
        self.name = name
        self.map = game_map
        self.color = color
        self.speed = 1110  # Pixel pro Sekunde
        self.width, self.height = SIZES['player']
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.health = 100
        self.max_health = 100
        self.inventory = [pistol]  # Waffen-Inventar (Liste)
        self.active_weapon_index = 0  # Gerade ausgewählte Waffe (Standard: Slot 0)
        self.shield = 0
        self.shield_timer = 0
        self.damage_mod = 0
        self.range_mod = 0
        self.firerate_mod = 0
        self.bulletsize_mod = 0
        self.gold = 500
        self.last_gold_tick = pygame.time.get_ticks()
        self.gold_per_tick = 1
        self.gold_tick_interval = 1200  # ms, also ca. alle 1,2 Sekunden 1 Gold

        if 'One' in self.name:
            self.team = "red"
        else:
            self.team = "blue"

        self.control_scheme = self.name  # z.B. "Player One", "Player Two"

        # Beide Spieler steuern sich mit WASD + Maus
        self.move_keys = {
            'up': pygame.K_w,
            'down': pygame.K_s,
            'left': pygame.K_a,
            'right': pygame.K_d
        }
       # self.shoot_key = pygame.K_SPACE  (drin gelassen für Controller steuerung später)

        self.projectile_cooldown = 0.5
        self.time_since_last_shot = 0

        # <--- IMAGE LADEN INNERHALB VON __init__!
        try:
            self.image = pygame.image.load("assets/sprites/player_idle.png").convert_alpha()
            self.has_sprite = True
        except Exception:
            self.image = None
            self.has_sprite = False

    def move(self, keys, delta_time, barriers=[], towers=[]):
        dx, dy = 0, 0
        if keys[self.move_keys['up']]:
            dy -= 1
        if keys[self.move_keys['down']]:
            dy += 1
        if keys[self.move_keys['left']]:
            dx -= 1
        if keys[self.move_keys['right']]:
            dx += 1

        move_speed = self.speed

        # --- X-Richtung ---
        if dx != 0:
            new_rect = self.rect.copy()
            new_rect.x += dx * move_speed * delta_time
            walkable, slow = self.map.is_walkable(new_rect)
            if walkable:
                actual_speed = move_speed * 0.3 if slow else move_speed  # 30% Speed!
                self.rect.x += dx * actual_speed * delta_time

        # --- Y-Richtung ---
        if dy != 0:
            new_rect = self.rect.copy()
            new_rect.y += dy * move_speed * delta_time
            walkable, slow = self.map.is_walkable(new_rect)
            if walkable:
                actual_speed = move_speed * 0.3 if slow else move_speed  # 30% Speed!
                self.rect.y += dy * actual_speed * delta_time

    def collides_with_entities(self, rect, entities):
        for ent in entities:
            ent_rect = pygame.Rect(*ent['rect'])
            if rect.colliderect(ent_rect):
                return True
        return False

    def get_active_weapon(self):
        return self.inventory[self.active_weapon_index] if self.inventory else None

    def switch_weapon(self, index):
        if 0 <= index < len(self.inventory):
            self.active_weapon_index = index

    def add_weapon(self, weapon):
        if len(self.inventory) < 3:  # Max 3 Waffen im Inventar, beliebig anpassbar
            self.inventory.append(weapon)
        else:
            # Optional: Älteste Waffe ersetzen
            self.inventory[self.active_weapon_index] = weapon

    def shoot(self, camera):
        import math

        active_weapon = self.get_active_weapon()
        if not active_weapon or getattr(active_weapon, "reloading", False):
            return None

        current_time = pygame.time.get_ticks() / 1000

        # Dauerfeuer-Logik: fire_rate ist die Mindestzeit zwischen zwei Schüssen!
        if current_time - getattr(self, "last_shot_time", 0) >= active_weapon.fire_rate:
            # Prüfen, ob noch Munition da ist:
            if active_weapon.ammo <= 0:
                active_weapon.reload()
                return None

            # Zeit des letzten Schusses merken (für Dauerfeuer bei gedrückt gehaltener Maustaste)
            self.last_shot_time = current_time

            # Maus-Position holen und auf Weltkoordinaten umrechnen:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            target_x = mouse_x + camera.x
            target_y = mouse_y + camera.y
            player_center = self.rect.center

            dx = target_x - player_center[0]
            dy = target_y - player_center[1]
            length = math.hypot(dx, dy)
            direction = (dx / length, dy / length) if length != 0 else (0, 0)

            projectiles = active_weapon.fire(self, direction)
            if not projectiles:
                return None
            # Wenn Multiplayer aktiv → Projektile melden
            if hasattr(self, "game") and self.game.multiplayer:
                self.game.multiplayer.send_projectile_data(projectiles)

            return projectiles

    def update_shield(self):
        # Schild läuft ab
        if self.shield > 0 and pygame.time.get_ticks() > self.shield_timer:
            self.shield = 0

    def take_damage(self, amount):
        self.update_shield()
        if self.shield > 0:
            absorb = min(amount, self.shield)
            self.shield -= absorb
            amount -= absorb
        self.health -= amount
        if self.health < 0:
            self.health = 0

    def is_dead(self):
        return self.health <= 0

    def drop_active_weapon(self, game_world):
        # Dropt die aktuell ausgewählte Waffe als Item auf den Boden (außer Startwaffe, wenn gewünscht)
        if not self.inventory:
            return
        weapon = self.get_active_weapon()
        if weapon:
            from item import Item  # Import hier, damit kein Zyklus beim Laden entsteht
            x = self.rect.centerx + 50
            y = self.rect.centery
            item = Item(x, y, type="weapon", name=weapon.name, weapon_ref=weapon.name.lower(), can_spawn=False)
            game_world.items.append(item)
            # Entferne Waffe aus Inventar
            self.inventory.pop(self.active_weapon_index)
            # Wähle ggf. neue aktive Waffe
            if self.active_weapon_index >= len(self.inventory):
                self.active_weapon_index = max(0, len(self.inventory) - 1)

    def update_gold(self):
        now = pygame.time.get_ticks()
        if now - self.last_gold_tick >= self.gold_tick_interval:
            self.gold += self.gold_per_tick
            self.last_gold_tick = now

    def draw(self, screen, camera):
        rect = camera.apply(self.rect)
        if self.has_sprite and self.image:
            screen.blit(self.image, rect)
        else:
            pygame.draw.rect(screen, self.color, rect)
            # HP- und Schildbalken direkt über dem Spieler
            bar_width = self.rect.width
            bar_height = 6
            bar_x = rect.x
            bar_y = rect.y - 10

            # HP-Balken
            if self.max_health > 0:
                hp_ratio = max(0, self.health / self.max_health)
            else:
                hp_ratio = 0
            pygame.draw.rect(screen, (50, 200, 50), (bar_x, bar_y, int(bar_width * hp_ratio), bar_height))

            # Schildbalken oben drüber (wenn Schild aktiv)
            if self.shield > 0:
                shield_ratio = min(1, self.shield / self.max_health)
                pygame.draw.rect(screen, (80, 180, 255),
                                 (bar_x, bar_y - bar_height, int(bar_width * shield_ratio), bar_height))


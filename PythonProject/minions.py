import pygame
import random
from weapons import Weapon, pistol as base_pistol  # Weapon-Klasse und Basis-Pistol importieren!

class Minion:
    def __init__(self, x, y, team="red", minion_type="melee"):
        self.x = x
        self.y = y
        self.team = team if team else "red"
        self.type = minion_type  # "melee" oder "ranged"
        self.width, self.height = 18, 18
        if self.type == "melee":
            self.color = (220, 60, 60) if self.team == "red" else (60, 120, 220)
        else:
            self.color = (255, 190, 60) if self.team == "red" else (80, 210, 255)
        self.health = 50
        self.max_health = 50
        self.speed = 370 + random.randint(-10, 10)
        self.rect = pygame.Rect(int(self.x), int(self.y), self.width, self.height)
        self.attack_damage = 12 if self.type == "melee" else 8
        self.attack_range = 24 if self.type == "melee" else 530  # Range-Minions weiter!
        self.attack_cooldown = 1.2 if self.type == "melee" else 2.1
        self.last_attack = 0
        self.projectiles = None  # Wird beim Update gesetzt
        self.dead = False
        self.death_time = 0

        if self.type == "ranged":
            # Jeder Minion bekommt eine eigene Pistole!
            self.weapon = Weapon(
                name=base_pistol.name,
                damage=base_pistol.damage,
                fire_rate=base_pistol.fire_rate,
                sound=base_pistol.sound,
                bullet_speed=base_pistol.bullet_speed,
                range=base_pistol.range,
                magazine_size=base_pistol.magazine_size,
                reload_time=base_pistol.reload_time,
                spray=base_pistol.spray,
                price=base_pistol.price,
                can_spawn=base_pistol.can_spawn,
                can_buy=base_pistol.can_buy,
                can_trade=base_pistol.can_trade
            )
        else:
            self.weapon = None

        if self.team == "red":
            self.target_x = 9600
        else:
            self.target_x = 100

    def update(self, delta_time, all_minions, players, towers, projectiles):
        self.projectiles = projectiles  # Für Schießen speichern
        if self.type == "ranged":
            # Nachlade-Logik für Minion!
            if self.weapon and self.weapon.reloading:
                self.weapon.update()  # Nachladeprozess abschließen
            if not self.try_attack(all_minions, players, towers, shoot=True):
                self._move_towards_target(delta_time)
        else:
            if not self.try_attack(all_minions, players, towers):
                self._move_towards_target(delta_time)

    def try_attack(self, all_minions, players, towers, shoot=False):
        now = pygame.time.get_ticks() / 1000
        targets = self.find_targets(all_minions, players, towers)
        for target in targets:
            if hasattr(target, "rect"):
                dx = target.rect.centerx - self.rect.centerx
                dy = target.rect.centery - self.rect.centery
                dist = (dx ** 2 + dy ** 2 ) ** 0.5
                if dist <= self.attack_range:
                    if now - self.last_attack > self.attack_cooldown:
                        if self.type == "ranged" and shoot and self.weapon and self.projectiles is not None:
                            # Schieße Projektil!
                            import math
                            length = math.hypot(dx, dy)
                            direction = (dx / length, dy / length) if length != 0 else (1, 0)
                            # Nachladen, wenn leer
                            if self.weapon.ammo <= 0:
                                self.weapon.reload()
                            else:
                                proj = self.weapon.fire(self, direction)
                                if proj:
                                    self.projectiles.extend(proj)
                        else:
                            # Nahkampf oder Range-Kontakt
                            if hasattr(target, "take_damage"):
                                target.take_damage(self.attack_damage)
                            elif hasattr(target, "health"):
                                target.health -= self.attack_damage
                        self.last_attack = now
                    return True
        return False

    def take_damage(self, amount, killer=None):
        self.health -= amount
        if self.health <= 0 and not self.dead:
            self.dead = True
            self.death_time = pygame.time.get_ticks()
            self.killed_by = killer  # Merke, wer den Kill gemacht hat

    def find_targets(self, all_minions, players, towers):
        targets = []
        # Feindliche Minions
        for other in all_minions:
            if hasattr(other, "team") and other is not self and other.team != self.team:
                targets.append(other)
        # Feindliche Spieler
        for player in players:
            if hasattr(player, "team") and player.team != self.team:
                targets.append(player)
        # Feindliche Türme
        for tower in towers:
            if tower['type'].startswith('tower_') and \
                    ((self.team == "red" and "right" in tower['type']) or (
                            self.team == "blue" and "left" in tower['type'])):
                # Simpler Rectangle-Wrapper für Map-Tower
                tower_rect = pygame.Rect(*tower['rect'])
                tower_wrapper = type("Tower", (), {})()
                tower_wrapper.rect = tower_rect
                tower_wrapper.health = tower.get('health', 100)  # Setze falls du später Tower-HP hast
                tower_wrapper.is_tower = True
                targets.append(tower_wrapper)
        return targets

    def _move_towards_target(self, delta_time):
        dx = self.target_x - self.x
        step = self.speed * delta_time
        if abs(dx) > step:
            self.x += step if dx > 0 else -step
            self.x += random.uniform(-1, 1)
        self.rect.x = int(self.x)

    def draw(self, screen, camera):
        rect = camera.apply(self.rect)
        pygame.draw.rect(screen, self.color, rect)
        # HP-Balken
        hp_ratio = self.health / self.max_health
        bar_w = self.width
        pygame.draw.rect(screen, (60,220,60), (rect.x, rect.y-7, int(bar_w * hp_ratio), 5))

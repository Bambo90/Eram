from assets.sounds import weapon_sounds
from constants import COLORS
from projectile import Projectile
import time
import math

class Weapon:
    def __init__(self, name, damage, fire_rate, sound, bullet_speed, range, magazine_size, reload_time, spray, price, can_spawn=True, can_buy=False, can_trade=True):
        self.name = name
        self.damage = damage
        self.fire_rate = fire_rate
        self.sound = sound
        self.bullet_speed = bullet_speed
        self.range = range
        self.magazine_size = magazine_size
        self.reload_time = reload_time
        self.spray = spray
        self.price = price
        self.can_spawn = can_spawn
        self.can_buy = can_buy
        self.can_trade = can_trade
        self.ammo = magazine_size
        self.reloading = False
        self.reload_start_time = 0

    def fire(self, player, direction):
        if self.ammo <= 0:
            # Hier später Reload-Logik einbauen!
            return []
        self.ammo -= 1

        size = 10
        offset = max(player.width, player.height) // 2 + size + 2
        proj_x = player.rect.centerx + direction[0] * offset
        proj_y = player.rect.centery + direction[1] * offset

        # Shotgun: mehrere Kugeln im Spread
        if self.name.lower() == "shotgun":
            projectiles = []
            spread_deg = 18  # Gesamtwinkel für 3 Kugeln
            bullets = 3
            mid_angle = math.atan2(direction[1], direction[0])
            for i in range(bullets):
                angle = mid_angle + math.radians(spread_deg) * (i - (bullets-1)/2) / (bullets-1)
                dir_x = math.cos(angle)
                dir_y = math.sin(angle)
                if i == 0 and self.sound:
                    self.sound.play()
                projectiles.append(
                    Projectile(
                        proj_x, proj_y, (dir_x, dir_y), self.damage, self.bullet_speed,
                        shooter=player, max_range=self.range, spray=self.spray
                    )
                )
            return projectiles  # Liste von Projektilen!
        else:
            # Sound-Logik: SMG läuft in Endlosschleife, andere Waffen nur einmal pro Schuss
            if self.name.lower() == "smg" and self.sound:
                if not self.sound.get_num_channels() > 0:
                    self.sound.play(-1)  # -1 = Loop solange gedrückt
            elif self.sound:
                self.sound.play()
            return [Projectile(
                proj_x, proj_y, direction, self.damage, self.bullet_speed,
                shooter=player, max_range=self.range, spray=self.spray
            )]

    def stop_sound(self):
        """Stoppt das Feuern/Sound (z.B. bei SMG wenn Maustaste losgelassen wird)."""
        if self.sound and self.name.lower() == "smg":
            self.sound.stop()

    def reload(self):
        if self.ammo < self.magazine_size and not getattr(self, "reloading", False):
            self.reloading = True
            self.reload_start_time = time.time()

    def update(self):
        if self.reloading:
            if time.time() - self.reload_start_time >= self.reload_time:
                self.ammo = self.magazine_size
                self.reloading = False
                # Reloadsound abspielen (nur wenn Sound vorhanden)
                from assets.sounds import weapon_sounds
                reload_sound = weapon_sounds.get('reload')
                if reload_sound:
                    reload_sound.play()

# Waffen-Objekte
pistol = Weapon(
    name="Pistol",
    damage=10,
    fire_rate=0.2,         # 5 Schüsse/Sek
    sound=weapon_sounds['pistol'],
    bullet_speed=400,
    range=500,
    magazine_size=12,
    reload_time=1.2,
    spray=5,
    price=100
)

shotgun = Weapon(
    name="Shotgun",
    damage=6,
    fire_rate=0.8,         # 1 Schuss/0.8 Sek
    sound=weapon_sounds['shotgun'],
    bullet_speed=320,
    range=380,
    magazine_size=6,
    reload_time=1.6,
    spray=22,
    price=350
)

smg = Weapon(
    name="SMG",
    damage=4,
    fire_rate=0.08,        # 12,5 Schüsse/Sek
    sound=weapon_sounds['smg'],
    bullet_speed=420,
    range=440,
    magazine_size=30,
    reload_time=1.7,
    spray=12,
    price=400
)

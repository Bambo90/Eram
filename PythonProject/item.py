import pygame
from assets.sounds import effect_sounds
from weapons import pistol, shotgun, smg  # Hier ALLE Waffen, die als Items spawnen können, importieren!

# Zuordnung Name → Waffenobjekt für Drops/Shop (bei Erweiterungen einfach ergänzen!)
WEAPON_REF_LOOKUP = {
    "pistol": pistol,
    "shotgun": shotgun,
    "smg": smg,
    # Weitere Waffen hier ergänzen!
}

class Item:
    def __init__(
        self,
        x,
        y,
        type="heal",
        name="Unbenannt",
        category="misc",
        spawn_color=(200,200,200),
        form="rect",
        can_spawn=True,
        can_buy=False,
        can_trade=True,
        desc="",
        size=28,
        effect=None,
        weapon_ref=None,
        price=0           # <---- NEU! Preis für Shop, Drops etc.
    ):
        self.x = x
        self.y = y
        self.type = type
        self.name = name
        self.category = category
        self.spawn_color = spawn_color
        self.form = form
        self.can_spawn = can_spawn
        self.can_buy = can_buy
        self.can_trade = can_trade
        self.desc = desc
        self.size = size
        self.effect = effect
        self.weapon_ref = weapon_ref
        self.price = price             # <---- NEU! Attribut speichern
        self.collected = False
        self.rect = pygame.Rect(int(self.x), int(self.y), self.size, self.size)

        # Sprite-Placeholder (wird genutzt, wenn Bild existiert)
        try:
            self.image = pygame.image.load(f"assets/sprites/item_{self.type}.png").convert_alpha()
            self.has_sprite = True
        except Exception:
            self.image = None
            self.has_sprite = False


    def draw(self, screen, camera):
        rect = camera.apply(self.rect)
        if self.has_sprite and self.image:
            screen.blit(self.image, rect)
        elif self.form == "circle":
            pygame.draw.ellipse(screen, self.spawn_color, rect)
        else:
            pygame.draw.rect(screen, self.spawn_color, rect)

    def apply_effect(self, player):
        # Waffen-Item: Waffe ins Inventar legen!
        if self.type == "weapon" and self.weapon_ref:
            weapon = WEAPON_REF_LOOKUP.get(self.weapon_ref)
            if weapon:
                player.add_weapon(weapon)
                print(f"{player.name} hat {weapon.name} erhalten!")
            else:
                print(f"Waffenreferenz '{self.weapon_ref}' nicht gefunden!")
        # Je nach Typ Effekte auslösen
        elif self.type == "heal":
            player.health = min(player.max_health, player.health + int(player.max_health * 0.5))
        elif self.type == "shield":
            player.shield = int(player.max_health)
            player.shield_timer = pygame.time.get_ticks() + 20000  # Schild für 20 Sek.
            effect_sounds["shield"].play()
        elif self.type == "dmg_up":
            player.damage_mod += 5  # Beispielwert
        elif self.type == "range_up":
            player.range_mod += 50  # Beispielwert
        elif self.type == "firerate_up":
            player.firerate_mod += 0.2  # Beispielwert
        elif self.type == "bulletsize_up":
            player.bulletsize_mod += 4  # Beispielwert


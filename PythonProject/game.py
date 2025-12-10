import pygame
import json
import random
from item import Item
from item_definitions import ITEM_DEFINITIONS
from constants import COLORS, SIZES
from map import Map
from player import Player
from camera import Camera
from minions import Minion
from projectile import Projectile
from assets.sounds import weapon_sounds
from map_objects import find_all_objects_with_tolerance, generate_entities_from_boxes
from build_map_entities import build_towers_from_map
import config_manager  # HIER importieren, damit es unten funktioniert


class Game:
    def __init__(self, screen, is_client=False):
        # pygame.font.init() RAUS – nur in main.py aufrufen!
        self.in_menu = False
        self.items = []
        self.last_item_spawn = 0  # Für sauberes Item-Timing
        self.screen = screen
        self.width, self.height = screen.get_size()
        pygame.display.set_caption("ERAM")
        self.clock = pygame.time.Clock()
        self.world_width = 10000
        self.world_height = 2760
        self.show_stats = False
        self.camera = Camera(self.width, self.height, self.world_width, self.world_height)
        self.left_mouse_down = False
        self.towers = build_towers_from_map("assets/images/ERAM_Map_V2.png")

        # HIER SPEICHERN WIR DEN STATUS
        self.is_client = is_client

        self.map = Map(self.width, self.height)

        with open("assets/entities_cache.json", "r") as f:
            entities = json.load(f)

        self.nexuses = [entities['nexus_left'][0], entities['nexus_right'][0]]
        self.barriers = entities['barrier_left'] + entities['barrier_right']
        self.walkable_areas = entities['walkable']
        self.no_go_areas = entities['no_go']

        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        self.running = True
        self.projectiles = []

        ###Minions Zeiten ###
        self.minion_spawn_timer = pygame.time.get_ticks() + 10000  # Erste Wave früher (10s, nicht 100s)
        self.minion_interval = 10000

        self.entities = {
            'players': [],
            'minions': [],
            'drops': []
        }

        # HIER benutzen wir self.is_client
        self.reset_players(self.is_client)

        # Multiplayer-Client (optional)
        self.multiplayer = None  # Wird nur gesetzt, wenn Spiel im Multiplayer läuft

    def reset_players(self, is_client=False):
        map_middle = self.height // 2
        left_start = 100
        right_start = self.world_width - 100 - SIZES['player'][0]
        y_offset = 100

        if is_client:
            p = Player(right_start, map_middle + y_offset, 'Player Two', self.map, COLORS['player_blue'])
            p.game = self  # Verknüpfe Spieler mit Game (für Multiplayer-Kommunikation)
            self.entities['players'] = [p]
        else:
            p = Player(left_start, map_middle + y_offset, 'Player One', self.map, COLORS['player_red'])
            p.game = self  # Verknüpfe Spieler mit Game (für Multiplayer-Kommunikation)
            self.entities['players'] = [p]

        # Kamera auf eigenen Spieler zentrieren
        if self.entities['players']:
            self.camera.x = self.entities['players'][0].rect.centerx - self.width // 2
            self.camera.y = self.entities['players'][0].rect.centery - self.height // 2
            self.camera.x = max(0, min(self.camera.x, self.world_width - self.width))
            self.camera.y = max(0, min(self.camera.y, self.world_height - self.height))

        self.projectiles = []

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self.width, self.height = event.w, event.h
                self.map.update_size(event.w, event.h)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.show_pause_menu()
                elif event.key == pygame.K_TAB:
                    self.show_stats = True
                elif event.key == pygame.K_r:
                    for player in self.entities['players']:
                        active_weapon = player.get_active_weapon()
                        if active_weapon:
                            active_weapon.reload()
                elif event.key == pygame.K_g:
                    for player in self.entities['players']:
                        player.drop_active_weapon(self)
                # Waffenwechsel mit 1/2/3
                elif event.key == pygame.K_1:
                    self.entities['players'][0].switch_weapon(0)
                elif event.key == pygame.K_2:
                    self.entities['players'][0].switch_weapon(1)
                elif event.key == pygame.K_3:
                    self.entities['players'][0].switch_weapon(2)
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_TAB:
                    self.show_stats = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1 and not self.in_menu:
                    self.left_mouse_down = True
                    # Nur Spieler 1 feuert per Maus (Nicht-SMG):
                    if self.entities['players']:
                        player = self.entities['players'][0]
                        active_weapon = player.get_active_weapon() if hasattr(player, "get_active_weapon") else None
                        if active_weapon and active_weapon.name.lower() != "smg":
                            projectiles = player.shoot(self.camera)
                            if projectiles:
                                self.projectiles.extend(projectiles)

            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.left_mouse_down = False
                    # SMG Sound stoppen, nur für Spieler 1!
                    if self.entities['players']:
                        player = self.entities['players'][0]
                        active_weapon = player.get_active_weapon() if hasattr(player, "get_active_weapon") else None
                        if active_weapon:
                            active_weapon.stop_sound()

    def update(self):
        keys = pygame.key.get_pressed()
        delta_time = self.clock.tick(60) / 1000
        self.camera.update()

        # Sicherstellen, dass keine leeren Minions oder Tower vorhanden sind
        try:
            for tower in self.towers:
                # Prüfen ob tower eine update Methode hat (Dictionary hat keine!)
                # Falls Towers Dictionaries sind, überspringen wir update
                if hasattr(tower, 'update'):
                    tower.update(pygame.time.get_ticks() / 1000, self.entities['minions'], self.projectiles)
        except Exception as e:
            # print("Fehler bei tower.update():", e) # Spam vermeiden
            pass

        # Spawn nur Items, die can_spawn == True haben
        if pygame.time.get_ticks() - self.last_item_spawn > 10000 and len(
                self.items) < 100:  # Spawnzeit in ms und max anzahl
            spawnable_items = [item for item in ITEM_DEFINITIONS if item["can_spawn"]]
            if spawnable_items:
                item_data = random.choice(spawnable_items)
                x = random.randint(100, self.map.frame_width - 100)
                y = random.randint(100, self.map.frame_height - 100)
                self.items.append(Item(x, y, **item_data))
                self.last_item_spawn = pygame.time.get_ticks() - 5000

        # --- PLAYER MOVEMENT ---
        for player in self.entities['players']:
            player.move(keys, delta_time, self.barriers, self.towers)

        for player in self.entities['players']:
            if hasattr(player, "weapon") and player.weapon:
                player.weapon.update()  # >>> Magazin/Nachlade-Logik!

        for player in self.entities['players']:
            if hasattr(player, "update_shield"):
                player.update_shield()

        # --- PLAYER SHOOTING / DAUERFEUER FÜR SMG (nur Spieler 1) ---
        if self.entities['players']:
            player = self.entities['players'][0]
            active_weapon = player.get_active_weapon() if hasattr(player, "get_active_weapon") else None
            if active_weapon and active_weapon.name.lower() == "smg":
                if self.left_mouse_down:
                    projectiles = player.shoot(self.camera)
                    if projectiles:
                        self.projectiles.extend(projectiles)

        # Player Gold
        for player in self.entities['players']:
            player.update_gold()
        # Nach Reload das der auch abgeschlossen wird
        for player in self.entities['players']:
            active_weapon = player.get_active_weapon() if hasattr(player, "get_active_weapon") else None
            if active_weapon:
                active_weapon.update()

        # Minion-Spawn
        now = pygame.time.get_ticks()
        if self.minion_spawn_timer == 0:
            self.minion_spawn_timer = now  # Startzeit merken (erste Wave später)
        if now - self.minion_spawn_timer > self.minion_interval:
            # --- Deine Wave-Spawn-Logik wie oben ---
            # RED WAVE
            for i in range(3):
                self.entities['minions'].append(Minion(150, self.height // 2 - 15 + i * 15, "red", "melee"))
            self.entities['minions'].append(Minion(150, self.height // 2 + 30, "red", "ranged"))
            # BLUE WAVE
            for i in range(3):
                self.entities['minions'].append(
                    Minion(self.world_width - 150, self.height // 2 - 15 + i * 15, "blue", "melee"))
            self.entities['minions'].append(Minion(self.world_width - 150, self.height // 2 + 30, "blue", "ranged"))
            self.minion_spawn_timer = now

        # Minion-Update
        all_minions = self.entities['minions']
        all_players = self.entities['players']
        all_towers = self.towers
        projectiles = self.projectiles

        for minion in all_minions[:]:
            minion.update(delta_time, all_minions, all_players, all_towers, projectiles)

            # Entferne tote Minions erst nach 0.5s (für Animation/Sound)
            self.entities['minions'] = [
                m for m in self.entities['minions'] if not (m.dead and pygame.time.get_ticks() - m.death_time > 500)
            ]

        # --- ITEM-KOLLISIONEN/EINSAMMELN ---
        for player in self.entities['players']:
            for item in self.items:
                if player.rect.colliderect(item.rect) and not item.collected:
                    item.collected = True
                    item.apply_effect(player)

        # Aufgesammelte Items entfernen:
        self.items = [item for item in self.items if not item.collected]

        # Multiplayer: Position an Server senden
        if self.multiplayer:
            self.multiplayer.send_position()

        # --- PROJECTILES (Flatten!) ---
        # Listen in self.projectiles auflösen:
        flat_projectiles = []
        for p in self.projectiles:
            if isinstance(p, list):
                flat_projectiles.extend(p)
            else:
                flat_projectiles.append(p)
        self.projectiles = flat_projectiles

        for projectile in self.projectiles[:]:
            projectile.update(delta_time)
            if projectile.is_out_of_frame():
                self.projectiles.remove(projectile)
                continue

            # Spieler trifft Spieler
            for player in self.entities['players']:
                if projectile.rect.colliderect(player.rect):
                    player.take_damage(projectile.damage)

                    # Multiplayer: Schaden an andere Seite melden
                    if self.multiplayer:
                        self.multiplayer.send_damage(player.name, projectile.damage)

                    if player.is_dead():
                        self.end_game(player)
                        return
                    self.projectiles.remove(projectile)
                    break

            # Spieler-/Minion-Projektile treffen Minions (nur Gegner!)
            for minion in self.entities['minions']:
                # Prüfe, ob das Projektil vom selben Team kommt wie das Ziel
                shooter_team = getattr(projectile.shooter, "team", None)
                if projectile.rect.colliderect(minion.rect) and minion.team != shooter_team:
                    minion.take_damage(projectile.damage, killer=projectile.shooter)
                    if minion.health <= 0 and hasattr(minion, "killed_by") and minion.killed_by:
                        if hasattr(minion.killed_by, "gold"):
                            minion.killed_by.gold += 15  # oder anderer Wert
                    self.projectiles.remove(projectile)
                    break

    def end_game(self, dead_player):
        winner = None
        for player in self.entities['players']:
            if player != dead_player:
                winner = player
                break

        # Fallback falls kein Winner gefunden (z.B. Einzelspieler tot)
        if winner:
            message = f"{winner.name} wins!"  # .name statt .control_scheme
        else:
            message = "GAME OVER"

        text_surface = self.font.render(message, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(self.width / 2, self.height / 2 - 50))

        restart_text = self.small_font.render("Press R to restart or Q to quit", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(self.width / 2, self.height / 2 + 50))

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        # WICHTIG: Hier fehlte self.is_client
                        self.reset_players(self.is_client)
                        return
                    elif event.key == pygame.K_q:
                        self.running = False
                        return

            self.screen.fill(COLORS['black'])
            self.screen.blit(text_surface, text_rect)
            self.screen.blit(restart_text, restart_rect)
            pygame.display.flip()

    def draw_health_bars(self):
        if not self.entities['players']:
            return

        p1 = self.entities['players'][0]

        # Player 1 (immer vorhanden)
        pygame.draw.rect(self.screen, (255, 0, 0), (10, 10, 200, 20))
        pygame.draw.rect(self.screen, (0, 255, 0), (10, 10, max(0, p1.health * 2), 20))
        gold_text = self.small_font.render(f"Gold: {p1.gold}", True, (255, 215, 0))
        self.screen.blit(gold_text, (10, 35))

        # Player 2 (nur wenn vorhanden)
        if len(self.entities['players']) > 1:
            p2 = self.entities['players'][1]
            pygame.draw.rect(self.screen, (255, 0, 0), (self.width - 210, 10, 200, 20))
            pygame.draw.rect(self.screen, (0, 255, 0), (self.width - 210, 10, max(0, p2.health * 2), 20))
            gold_text = self.small_font.render(f"Gold: {p2.gold}", True, (255, 215, 0))
            self.screen.blit(gold_text, (self.width - 110, 35))

        # Waffendaten & Inventar
        for i, player in enumerate(self.entities['players']):
            active_weapon = player.get_active_weapon() if hasattr(player, "get_active_weapon") else None
            if active_weapon:
                mag_text = f"{active_weapon.ammo}/{active_weapon.magazine_size}"
                reload_text = " (Nachladen...)" if active_weapon.reloading else ""
                waffe_text = f"{active_weapon.name}: {mag_text}{reload_text}"
                color = (255, 255, 128) if active_weapon.reloading else (220, 220, 220)
                text_surface = self.small_font.render(waffe_text, True, color)
                if i == 0:
                    self.screen.blit(text_surface, (10, 55))
                elif i == 1:
                    self.screen.blit(text_surface, (self.width - 210, 55))

            inv_names = [w.name for w in player.inventory]
            inv_text = f"Inventar: {', '.join(inv_names)}"
            color = (180, 180, 220)
            text_surface = self.small_font.render(inv_text, True, color)
            if i == 0:
                self.screen.blit(text_surface, (10, 75))
            elif i == 1:
                self.screen.blit(text_surface, (self.width - 210, 75))

    def draw(self):
        self.map.draw(self.screen, self.camera)

        # Tower zeichnen (Teamfarbe!)
        for tower in self.towers:
            x, y, w, h = tower['rect']
            # Farbe wählen je nach Typ
            if tower['type'] == 'tower_left':
                color = (180, 40, 40)
            else:
                color = (40, 140, 180)
            # Nur zeichnen wenn im Bild
            rect = pygame.Rect(x, y, w, h)
            # Einfaches Culling
            if self.camera.apply(rect).colliderect(self.screen.get_rect()):
                pygame.draw.rect(self.screen, color, self.camera.apply(rect), 0)

        # Nexuses zeichnen (Teamfarbe!)
        for nexus in self.nexuses:
            x, y, w, h = nexus['rect']
            if nexus['type'] == 'nexus_left':
                color = (245, 155, 20)
            else:
                color = (50, 100, 200)
            pygame.draw.rect(self.screen, color, self.camera.apply(pygame.Rect(x, y, w, h)), 0)

        # Barrieren zeichnen
        for barrier in self.barriers:
            x, y, w, h = barrier['rect']
            if barrier['type'] == 'barrier_left':
                color = (25, 70, 0)
            else:
                color = (25, 75, 1)
            pygame.draw.rect(self.screen, color, self.camera.apply(pygame.Rect(x, y, w, h)), 0)

        for item in self.items:
            item.draw(self.screen, self.camera)

        # Spieler
        for player in self.entities['players']:
            player.draw(self.screen, self.camera)
        # Minions
        for minion in self.entities['minions']:
            minion.draw(self.screen, self.camera)

        # Projektile
        for projectile in self.projectiles:
            projectile.draw(self.screen, self.camera)

        self.draw_health_bars()

        if self.show_stats:
            self.draw_stats_window()

        pygame.display.flip()

    def show_pause_menu(self):
        self.in_menu = True
        from menu import Menu
        pause_menu = Menu(self.screen, self.width, self.height)
        action = pause_menu.main_menu()
        self.in_menu = False

        # HIER Scrollspeed aktualisieren:
        new_scroll_speed = config_manager.load_config().get("scroll_speed", 50)
        self.camera.scroll_speed = new_scroll_speed

        if action == "play":
            return
        elif action == "quit":
            self.running = False

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
        pygame.quit()

    def draw_stats_window(self):
        # Fenster
        stats_rect = pygame.Rect(self.width // 2 - 220, 80, 440, 60 + 40 * len(self.entities['players']))
        pygame.draw.rect(self.screen, (30, 30, 40), stats_rect, border_radius=15)
        pygame.draw.rect(self.screen, (70, 120, 200), stats_rect, width=2, border_radius=15)

        font = pygame.font.SysFont(None, 28)
        head = font.render("Spieler     |  HP  |  Schild  |  DMG Flat  |  DPS", True, (220, 220, 220))
        self.screen.blit(head, (stats_rect.x + 30, stats_rect.y + 10))

        for i, player in enumerate(self.entities['players']):
            p_hp = f"{player.health}/{player.max_health}"
            p_shield = str(getattr(player, "shield", 0))
            p_dmg = str(getattr(player, "damage_mod", 0))
            p_dps = str(getattr(player, "firerate_mod", 0))
            row = font.render(
                f"{player.name}    |   {p_hp}   |   {p_shield}   |    {p_dmg}     |   {p_dps}",
                True, player.color)
            self.screen.blit(row, (stats_rect.x + 30, stats_rect.y + 45 + i * 35))
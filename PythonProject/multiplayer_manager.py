# Datei: multiplayer_manager.py
import pygame
import threading
import json
from network.client import start_client

class MultiplayerClient:
    def __init__(self, game_instance, ip="127.0.0.1", port=5001):
        self.conn = start_client(ip, port)
        self.game = game_instance
        self.running = True
        if self.conn:
            threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        while self.running:
            try:
                data = self.conn.recv(1024)
                if data:
                    msg = json.loads(data.decode())
                    self.handle_message(msg)
            except:
                break

    def handle_message(self, msg):
        if msg["type"] == "position":
            # Beispiel: setze Position von Player Two
            # Player 2 automatisch erzeugen, falls nicht vorhanden
            while len(self.game.entities['players']) < 2:
                from player import Player
                from constants import COLORS
                p = Player(300, 300, "Player Two", self.game.map, COLORS['player_blue'])
                self.game.entities['players'].append(p)

            player = self.game.entities['players'][1]

            player.rect.x = msg["x"]
            player.rect.y = msg["y"]

        elif msg["type"] == "projectile":
            from projectile import Projectile
            proj = Projectile(
                msg["x"],
                msg["y"],
                (msg["dx"], msg["dy"]),
                msg["damage"],
                msg["speed"]
            )
            self.game.projectiles.append(proj)

        elif msg["type"] == "damage":
            for p in self.game.entities['players']:
                if p.name == msg["target"]:
                    p.take_damage(msg["amount"])
                    break

    def send_position(self):
        if not self.conn:
            return
        p = self.game.entities['players'][0]
        msg = {
            "type": "position",
            "x": int(p.rect.x),
            "y": int(p.rect.y)
        }
        try:
            self.conn.sendall(json.dumps(msg).encode())
        except:
            pass

    def send_projectile_data(self, projectiles):
        if not self.conn:
            return
        for proj in projectiles:
            msg = {
                "type": "projectile",
                "x": int(proj.x),
                "y": int(proj.y),
                "dx": proj.direction[0],
                "dy": proj.direction[1],
                "damage": proj.damage,
                "speed": proj.speed
            }
            try:
                self.conn.sendall(json.dumps(msg).encode())
            except:
                pass

    def send_damage(self, target_name, amount):
        if not self.conn:
            return
        msg = {
            "type": "damage",
            "target": target_name,
            "amount": amount
        }
        try:
            self.conn.sendall(json.dumps(msg).encode())
        except:
            pass

ITEM_DEFINITIONS = [
    # Verteidigung
    {
        "type": "shield",
        "name": "Schild",
        "category": "defense",
        "spawn_color": (50, 200, 50),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Schild für 20s mit 100% Lebenspunkten."
    },
    {
        "type": "heal",
        "name": "Heiltrank",
        "category": "defense",
        "spawn_color": (50, 255, 50),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Heilt 50% des maximalen Lebens."
    },
    # DPS
    {
        "type": "dmg_up",
        "name": "DMG UP",
        "category": "dps",
        "spawn_color": (255, 90, 90),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Erhöht Schaden aller Waffen (nicht Items)."
    },
    {
        "type": "range_up",
        "name": "Range UP",
        "category": "dps",
        "spawn_color": (255, 130, 130),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Erhöht Reichweite aller Waffen (nicht Items)."
    },
    {
        "type": "firerate_up",
        "name": "Firerate UP",
        "category": "dps",
        "spawn_color": (255, 150, 150),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Erhöht Feuerrate aller Waffen (nicht Items)."
    },
    {
        "type": "bulletsize_up",
        "name": "Bulletsize UP",
        "category": "dps",
        "spawn_color": (255, 170, 170),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Vergrößert Projektile aller Waffen (nicht Items)."
    },
    # Aktive Items
    {
        "type": "splittergrenade",
        "name": "Splittergranate",
        "category": "active",
        "spawn_color": (90, 200, 255),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Area Damage im Wirkungsbereich."
    },
    {
        "type": "smoke_grenade",
        "name": "Rauchgranate",
        "category": "active",
        "spawn_color": (130, 220, 255),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Versteckt Spieler im Rauch (ovale Fläche, spezielles Grau)."
    },
    {
        "type": "mine",
        "name": "Mine",
        "category": "active",
        "spawn_color": (110, 210, 255),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Platzierbar, wird von Gegnern ausgelöst und tötet sofort."
    },
    {
        "type": "barrier",
        "name": "Barriere",
        "category": "active",
        "spawn_color": (150, 220, 255),
        "form": "circle",
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "desc": "Platziert eine temporäre Barriere (wie Map-Barriere)."
    },
# Pistol
    {
        "name": "pistol",
        "type": "weapon",
        "weapon_ref": "pistol",   # So kannst du später aus dem Namen das Objekt in weapons.py nehmen!
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "price": 1000
    },
    # Shotgun
    {
        "name": "Shotgun",
        "type": "weapon",
        "weapon_ref": "shotgun",   # So kannst du später aus dem Namen das Objekt in weapons.py nehmen!
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "price": 1500
    },
    # smg
    {
        "name": "smg",
        "type": "weapon",
        "weapon_ref": "smg",   # So kannst du später aus dem Namen das Objekt in weapons.py nehmen!
        "can_spawn": True,
        "can_buy": True,
        "can_trade": True,
        "price": 2000
    },

]

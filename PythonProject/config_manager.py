import json
import os

CONFIG_FILE = "game_config.json"


def load_config():
    default_config = {
        "volume": 0.5,
        "fullscreen": True
    }
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                # Sicherstellen dass alle benötigten Felder vorhanden sind
                for key in default_config:
                    if key not in config:
                        config[key] = default_config[key]
                return config
        return default_config
    except Exception as e:
        print(f"Config load error: {e}")
        return default_config


def save_config(config):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=4)
        print(f"Config saved: {config}")  # Debug-Ausgabe
    except Exception as e:
        print(f"Config save error: {e}")
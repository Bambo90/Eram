import pygame
import os

pygame.mixer.init()
weapon_sounds = {}
effect_sounds = {}

def load_single_sound(path):
    """Lädt einen Sound und gibt None zurück, wenn die Datei fehlt oder fehlerhaft ist."""
    try:
        return pygame.mixer.Sound(path)
    except Exception as e:
        print(f"Fehler beim Laden von {path}: {e}")
        return None

def load_sounds():
    global weapon_sounds, effect_sounds
    weapon_sounds = {
        'pistol': load_single_sound(os.path.join('assets', 'sounds', 'Weapons', 'pistol.wav')),
        'shotgun': load_single_sound(os.path.join('assets', 'sounds', 'Weapons', 'shotgun.wav')),
        'smg': load_single_sound(os.path.join('assets', 'sounds', 'Weapons', 'smg.wav')),
        'reload': load_single_sound(os.path.join('assets', 'sounds', 'Weapons', 'reload.wav')),
    }

    effect_sounds = {
        'shield': load_single_sound(os.path.join('assets', 'sounds', 'arcade_ui_6.wav')),
        # Weitere Effektsounds hier!
    }

def set_global_volume(volume):
    for sound in list(weapon_sounds.values()) + list(effect_sounds.values()):
        if sound:
            sound.set_volume(volume)
    print(f"Volume set to: {volume}")

# Beim Import automatisch laden
load_sounds()

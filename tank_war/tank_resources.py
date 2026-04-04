import os
import pygame

IMAGES_DIR = os.path.join(os.path.dirname(__file__), 'resources', 'images')
SOUNDS_DIR = os.path.join(os.path.dirname(__file__), 'resources', 'sounds')

class ResourceManager:
    def __init__(self):
        self.images = {}
        self.sounds = {}

    def load_image(self, name, path=None):
        if name in self.images:
            return self.images[name]
        
        if path is None:
            path = os.path.join(IMAGES_DIR, f'img_{name}.png')
        
        try:
            if os.path.exists(path):
                image = pygame.image.load(path).convert_alpha()
            else:
                image = self.create_placeholder_image(name)
            self.images[name] = image
            return image
        except Exception as e:
            print(f"Failed to load image {name}: {e}")
            return self.create_placeholder_image(name)

    def create_placeholder_image(self, name):
        size = 40
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        
        colors = {
            'tank_player1': (0, 255, 0),
            'tank_player2': (0, 0, 255),
            'tank_ai': (255, 0, 0),
            'bullet': (255, 255, 0),
            'brick': (139, 69, 19),
            'steel': (128, 128, 128),
            'water': (0, 191, 255),
            'base': (255, 215, 0),
            'legacy_tank': (128, 0, 128)
        }
        
        color = colors.get(name, (200, 200, 200))
        pygame.draw.rect(surface, color, (0, 0, size, size))
        pygame.draw.rect(surface, (0, 0, 0), (0, 0, size, size), 2)
        
        return surface

    def load_sound(self, name, path=None):
        if name in self.sounds:
            return self.sounds[name]
        
        if path is None:
            path = os.path.join(SOUNDS_DIR, f'sound_{name}.wav')
        
        try:
            if os.path.exists(path):
                sound = pygame.mixer.Sound(path)
                self.sounds[name] = sound
                return sound
        except Exception as e:
            print(f"Failed to load sound {name}: {e}")
        return None

    def release_resources(self):
        self.images.clear()
        self.sounds.clear()

_resource_manager = None

def get_resource_manager():
    global _resource_manager
    if _resource_manager is None:
        _resource_manager = ResourceManager()
    return _resource_manager

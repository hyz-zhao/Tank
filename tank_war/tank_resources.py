import os
import pygame
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False

RESOURCES_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'resources')
IMAGES_PATH = os.path.join(RESOURCES_PATH, 'images')
SOUNDS_PATH = os.path.join(RESOURCES_PATH, 'sounds')
CONFIG_PATH = os.path.join(RESOURCES_PATH, 'config')
DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

class ResourceManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ResourceManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._images = {}
        self._sounds = {}
        self._config = None
    
    def load_image(self, filename):
        if filename not in self._images:
            filepath = os.path.join(IMAGES_PATH, filename)
            if os.path.exists(filepath):
                self._images[filename] = pygame.image.load(filepath).convert_alpha()
            else:
                return None
        return self._images[filename]
    
    def create_tank_surface(self, color, size=40):
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        body_rect = pygame.Rect(4, 4, size - 8, size - 8)
        pygame.draw.rect(surface, color, body_rect)
        turret_rect = pygame.Rect(size // 2 - 4, 2, 8, size // 2)
        pygame.draw.rect(surface, color, turret_rect)
        track_width = 6
        pygame.draw.rect(surface, (50, 50, 50), (0, 4, track_width, size - 8))
        pygame.draw.rect(surface, (50, 50, 50), (size - track_width, 4, track_width, size - 8))
        return surface
    
    def create_bullet_surface(self, color, size=8):
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(surface, color, (size // 2, size // 2), size // 2)
        return surface
    
    def create_wall_surface(self, wall_type, size=40):
        surface = pygame.Surface((size, size), pygame.SRCALPHA)
        if wall_type == 'brick':
            brick_color = (139, 69, 19)
            pygame.draw.rect(surface, brick_color, (0, 0, size, size))
            for i in range(0, size, 10):
                pygame.draw.line(surface, (100, 50, 10), (0, i), (size, i), 1)
                offset = 5 if (i // 10) % 2 == 0 else 0
                for j in range(offset, size, 10):
                    pygame.draw.line(surface, (100, 50, 10), (j, i), (j, i + 10), 1)
        elif wall_type == 'steel':
            steel_color = (128, 128, 128)
            pygame.draw.rect(surface, steel_color, (0, 0, size, size))
            pygame.draw.rect(surface, (180, 180, 180), (2, 2, size - 4, size - 4), 2)
            pygame.draw.line(surface, (100, 100, 100), (0, 0), (size, size), 1)
            pygame.draw.line(surface, (100, 100, 100), (size, 0), (0, size), 1)
        elif wall_type == 'water':
            water_color = (0, 100, 200)
            pygame.draw.rect(surface, water_color, (0, 0, size, size))
            for i in range(0, size, 8):
                wave_offset = (i // 8) % 2 * 4
                pygame.draw.arc(surface, (100, 150, 255), 
                              (wave_offset, i, 16, 8), 0, 3.14, 1)
        return surface
    
    def load_sound(self, filename):
        if filename not in self._sounds:
            filepath = os.path.join(SOUNDS_PATH, filename)
            if os.path.exists(filepath):
                self._sounds[filename] = pygame.mixer.Sound(filepath)
            else:
                return None
        return self._sounds[filename]
    
    def load_config(self, config_name='default_config.yaml'):
        if self._config is None:
            filepath = os.path.join(CONFIG_PATH, config_name)
            if os.path.exists(filepath) and YAML_AVAILABLE:
                with open(filepath, 'r', encoding='utf-8') as f:
                    self._config = yaml.safe_load(f)
            else:
                self._config = self._get_default_config()
        return self._config
    
    def _get_default_config(self):
        return {
            'game': {'title': '坦克大战', 'fps': 60, 'screen_width': 800, 'screen_height': 600},
            'tank': {
                'player1': {'speed': 3, 'bullet_speed': 7, 'bullet_cooldown': 500, 'lives': 3},
                'player2': {'speed': 3, 'bullet_speed': 7, 'bullet_cooldown': 500, 'lives': 3}
            },
            'ai': {
                'easy': {'speed': 1.5, 'bullet_speed': 4, 'bullet_cooldown': 1500, 'turn_interval': 2000, 'count': 3},
                'normal': {'speed': 2.0, 'bullet_speed': 5, 'bullet_cooldown': 1200, 'turn_interval': 1500, 'count': 4},
                'hard': {'speed': 2.5, 'bullet_speed': 6, 'bullet_cooldown': 800, 'turn_interval': 1000, 'count': 5}
            },
            'map': {'tile_size': 40, 'brick_wall_density': 0.15, 'steel_wall_density': 0.05, 'water_density': 0.05},
            'scoring': {'enemy_destroyed': 100, 'brick_wall_destroyed': 10},
            'level': {'enemy_increment': 1, 'speed_increment': 0.2, 'max_level': 10},
            'colors': {
                'background': [0, 0, 0],
                'player1': [0, 255, 0],
                'player2': [0, 128, 255],
                'enemy': [255, 0, 0],
                'brick_wall': [139, 69, 19],
                'steel_wall': [128, 128, 128],
                'water': [0, 100, 200],
                'bullet': [255, 255, 0]
            }
        }
    
    def get_data_path(self):
        return DATA_PATH
    
    def cleanup(self):
        self._images.clear()
        self._sounds.clear()
        self._config = None


def get_resource_manager():
    return ResourceManager()

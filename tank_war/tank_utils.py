import os

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
CONFIG_DIR = os.path.join(os.path.dirname(__file__), 'resources', 'config')
DEFAULT_CONFIG_PATH = os.path.join(CONFIG_DIR, 'default_config.yaml')
SCORE_FILE_PATH = os.path.join(DATA_DIR, 'high_score.txt')

DEFAULT_CONFIG = {
    'game': {
        'screen_width': 800,
        'screen_height': 600,
        'fps': 60
    },
    'player': {
        'speed': 3,
        'bullet_speed': 5,
        'bullet_cooldown': 500,
        'initial_lives': 3
    },
    'ai': {
        'base_speed': 2,
        'bullet_speed': 4,
        'bullet_cooldown': 1000,
        'min_enemies': 3,
        'max_enemies': 5,
        'turn_interval': 1000
    },
    'level': {
        'base_enemy_count': 3,
        'enemy_count_increase': 1,
        'speed_increase': 0.2
    },
    'scoring': {
        'enemy_tank': 100,
        'brick_wall': 10
    }
}

def check_collision(rect1, rect2):
    return rect1.colliderect(rect2)

def load_config():
    try:
        import yaml
        if os.path.exists(DEFAULT_CONFIG_PATH):
            with open(DEFAULT_CONFIG_PATH, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
    except (ImportError, Exception):
        pass
    return DEFAULT_CONFIG.copy()

def load_high_score():
    if not os.path.exists(SCORE_FILE_PATH):
        return 0
    try:
        with open(SCORE_FILE_PATH, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            return int(content) if content else 0
    except (ValueError, IOError):
        return 0

def save_high_score(score):
    os.makedirs(DATA_DIR, exist_ok=True)
    try:
        with open(SCORE_FILE_PATH, 'w', encoding='utf-8') as f:
            f.write(str(score))
    except IOError:
        pass

def calculate_score(enemies_destroyed, bricks_destroyed, config):
    enemy_score = enemies_destroyed * config['scoring']['enemy_tank']
    brick_score = bricks_destroyed * config['scoring']['brick_wall']
    return enemy_score + brick_score

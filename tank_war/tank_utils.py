import os
import pygame
from tank_war.tank_resources import get_resource_manager, DATA_PATH

DIRECTION_UP = 0
DIRECTION_RIGHT = 1
DIRECTION_DOWN = 2
DIRECTION_LEFT = 3

DIRECTION_VECTORS = {
    DIRECTION_UP: (0, -1),
    DIRECTION_RIGHT: (1, 0),
    DIRECTION_DOWN: (0, 1),
    DIRECTION_LEFT: (-1, 0)
}

def check_rect_collision(rect1, rect2):
    return rect1.colliderect(rect2)

def check_collision_with_list(rect, obstacle_list):
    for obstacle in obstacle_list:
        if rect.colliderect(obstacle.rect):
            return obstacle
    return None

def get_distance(pos1, pos2):
    return ((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2) ** 0.5

def rotate_surface(surface, direction):
    if direction == DIRECTION_UP:
        return surface
    elif direction == DIRECTION_RIGHT:
        return pygame.transform.rotate(surface, -90)
    elif direction == DIRECTION_DOWN:
        return pygame.transform.rotate(surface, 180)
    elif direction == DIRECTION_LEFT:
        return pygame.transform.rotate(surface, 90)
    return surface

class ScoreManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ScoreManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._current_score = 0
        self._high_score = 0
        self._score_file = os.path.join(DATA_PATH, 'high_score.txt')
        self._load_high_score()
    
    def _load_high_score(self):
        if os.path.exists(self._score_file):
            try:
                with open(self._score_file, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        self._high_score = int(content)
            except (ValueError, IOError):
                self._high_score = 0
    
    def _save_high_score(self):
        os.makedirs(os.path.dirname(self._score_file), exist_ok=True)
        with open(self._score_file, 'w', encoding='utf-8') as f:
            f.write(str(self._high_score))
    
    def add_score(self, points):
        self._current_score += points
        if self._current_score > self._high_score:
            self._high_score = self._current_score
            self._save_high_score()
    
    def get_current_score(self):
        return self._current_score
    
    def get_high_score(self):
        return self._high_score
    
    def reset_current_score(self):
        self._current_score = 0
    
    def reset_all(self):
        self._current_score = 0


def get_score_manager():
    return ScoreManager()


class GameState:
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3
    LEVEL_COMPLETE = 4
    VICTORY = 5


class GameMode:
    SINGLE = 1
    COOP = 2

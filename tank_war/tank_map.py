import random
import pygame
from tank_war.tank_resources import get_resource_manager
from tank_war.tank_utils import DIRECTION_UP, DIRECTION_DOWN

TILE_EMPTY = 0
TILE_BRICK = 1
TILE_STEEL = 2
TILE_WATER = 3

class Obstacle:
    def __init__(self, x, y, obstacle_type, tile_size):
        self.x = x
        self.y = y
        self.obstacle_type = obstacle_type
        self.tile_size = tile_size
        self.rect = pygame.Rect(x, y, tile_size, tile_size)
        self._load_surface()
    
    def _load_surface(self):
        resource_manager = get_resource_manager()
        if self.obstacle_type == TILE_BRICK:
            self.surface = resource_manager.create_wall_surface('brick', self.tile_size)
        elif self.obstacle_type == TILE_STEEL:
            self.surface = resource_manager.create_wall_surface('steel', self.tile_size)
        elif self.obstacle_type == TILE_WATER:
            self.surface = resource_manager.create_wall_surface('water', self.tile_size)
        else:
            self.surface = None
    
    def can_be_destroyed(self):
        return self.obstacle_type == TILE_BRICK
    
    def can_pass_through(self):
        return self.obstacle_type == TILE_WATER
    
    def is_solid(self):
        return self.obstacle_type in (TILE_BRICK, TILE_STEEL)
    
    def draw(self, screen):
        if self.surface:
            screen.blit(self.surface, (self.x, self.y))


class GameMap:
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.resource_manager = get_resource_manager()
        config = self.resource_manager.load_config()
        self.tile_size = config['map']['tile_size']
        self.cols = screen_width // self.tile_size
        self.rows = screen_height // self.tile_size
        self.obstacles = []
        self.spawn_zones = []
    
    def generate_map(self, level=1):
        self.obstacles = []
        self._setup_spawn_zones()
        config = self.resource_manager.load_config()
        map_config = config['map']
        brick_density = map_config['brick_wall_density'] + (level - 1) * 0.02
        steel_density = map_config['steel_wall_density'] + (level - 1) * 0.01
        water_density = map_config['water_density']
        brick_density = min(brick_density, 0.3)
        steel_density = min(steel_density, 0.15)
        for row in range(self.rows):
            for col in range(self.cols):
                if self._is_in_spawn_zone(col * self.tile_size, row * self.tile_size):
                    continue
                x = col * self.tile_size
                y = row * self.tile_size
                rand_val = random.random()
                if rand_val < brick_density:
                    self.obstacles.append(Obstacle(x, y, TILE_BRICK, self.tile_size))
                elif rand_val < brick_density + steel_density:
                    self.obstacles.append(Obstacle(x, y, TILE_STEEL, self.tile_size))
                elif rand_val < brick_density + steel_density + water_density:
                    self.obstacles.append(Obstacle(x, y, TILE_WATER, self.tile_size))
    
    def _setup_spawn_zones(self):
        player1_spawn = (self.tile_size * 2, self.screen_height - self.tile_size * 3)
        player2_spawn = (self.screen_width - self.tile_size * 4, self.screen_height - self.tile_size * 3)
        enemy_spawns = [
            (self.tile_size, self.tile_size),
            (self.screen_width // 2 - self.tile_size, self.tile_size),
            (self.screen_width - self.tile_size * 2, self.tile_size)
        ]
        self.spawn_zones = [player1_spawn, player2_spawn] + enemy_spawns
    
    def _is_in_spawn_zone(self, x, y):
        for zone_x, zone_y in self.spawn_zones:
            if (zone_x - self.tile_size <= x <= zone_x + self.tile_size * 2 and
                zone_y - self.tile_size <= y <= zone_y + self.tile_size * 2):
                return True
        return False
    
    def get_player_spawn(self, player_num):
        if player_num == 1:
            return (self.tile_size * 2, self.screen_height - self.tile_size * 2)
        else:
            return (self.screen_width - self.tile_size * 3, self.screen_height - self.tile_size * 2)
    
    def get_enemy_spawn_positions(self, count):
        positions = [
            (self.tile_size, self.tile_size),
            (self.screen_width // 2 - self.tile_size, self.tile_size),
            (self.screen_width - self.tile_size * 2, self.tile_size),
            (self.tile_size * 3, self.tile_size),
            (self.screen_width - self.tile_size * 4, self.tile_size)
        ]
        return positions[:count]
    
    def check_collision(self, rect):
        for obstacle in self.obstacles:
            if obstacle.is_solid() and rect.colliderect(obstacle.rect):
                return obstacle
        return None
    
    def check_water_collision(self, rect):
        for obstacle in self.obstacles:
            if obstacle.obstacle_type == TILE_WATER and rect.colliderect(obstacle.rect):
                return obstacle
        return None
    
    def destroy_obstacle(self, obstacle):
        if obstacle and obstacle.can_be_destroyed():
            if obstacle in self.obstacles:
                self.obstacles.remove(obstacle)
                return True
        return False
    
    def get_obstacles(self):
        return self.obstacles
    
    def draw(self, screen):
        for obstacle in self.obstacles:
            obstacle.draw(screen)
    
    def clear(self):
        self.obstacles = []

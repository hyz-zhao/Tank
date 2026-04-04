import random
import pygame
from tank_war.tank_resources import get_resource_manager
from tank_war.tank_utils import (
    DIRECTION_UP, DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT,
    DIRECTION_VECTORS, rotate_surface, check_rect_collision
)
from tank_war.tank_player import Bullet

class AITank:
    def __init__(self, x, y, ai_id, config, color=(255, 0, 0)):
        self.x = x
        self.y = y
        self.ai_id = ai_id
        self.color = color
        self.size = 40
        self.direction = DIRECTION_DOWN
        self.speed = config['speed']
        self.bullet_speed = config['bullet_speed']
        self.bullet_cooldown = config['bullet_cooldown']
        self.turn_interval = config['turn_interval']
        self.last_shot_time = 0
        self.last_turn_time = 0
        self.bullets = []
        self.active = True
        self.rect = pygame.Rect(x, y, self.size, self.size)
        self._create_surface()
    
    def _create_surface(self):
        resource_manager = get_resource_manager()
        legacy_img = resource_manager.load_image('legacy_tank.png')
        if legacy_img:
            self.base_surface = legacy_img
        else:
            self.base_surface = resource_manager.create_tank_surface(self.color, self.size)
    
    def get_surface(self):
        return rotate_surface(self.base_surface, self.direction)
    
    def _get_random_direction(self):
        return random.choice([DIRECTION_UP, DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT])
    
    def _can_move(self, direction, game_map, tanks):
        dx, dy = DIRECTION_VECTORS[direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        new_rect = pygame.Rect(new_x, new_y, self.size, self.size)
        if new_x < 0 or new_x + self.size > game_map.screen_width:
            return False
        if new_y < 0 or new_y + self.size > game_map.screen_height:
            return False
        obstacle = game_map.check_collision(new_rect)
        if obstacle:
            return False
        water = game_map.check_water_collision(new_rect)
        if water:
            return False
        for tank in tanks:
            if tank != self and hasattr(tank, 'active') and tank.active:
                if check_rect_collision(new_rect, tank.rect):
                    return False
        return True
    
    def move(self, game_map, tanks):
        if self._can_move(self.direction, game_map, tanks):
            dx, dy = DIRECTION_VECTORS[self.direction]
            self.x += dx * self.speed
            self.y += dy * self.speed
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)
        else:
            self.direction = self._get_random_direction()
    
    def should_turn(self, current_time):
        if current_time - self.last_turn_time >= self.turn_interval:
            self.last_turn_time = current_time
            return True
        return False
    
    def should_shoot(self, current_time):
        if current_time - self.last_shot_time >= self.bullet_cooldown:
            return random.random() < 0.3
        return False
    
    def shoot(self, current_time):
        bullet_x = self.x + self.size // 2
        bullet_y = self.y + self.size // 2
        dx, dy = DIRECTION_VECTORS[self.direction]
        bullet_x += dx * (self.size // 2)
        bullet_y += dy * (self.size // 2)
        bullet = Bullet(bullet_x, bullet_y, self.direction, 
                       self.bullet_speed, -self.ai_id, self.color)
        self.bullets.append(bullet)
        self.last_shot_time = current_time
    
    def update(self, game_map, tanks, current_time):
        if not self.active:
            return
        if self.should_turn(current_time):
            self.direction = self._get_random_direction()
        self.move(game_map, tanks)
        if self.should_shoot(current_time):
            self.shoot(current_time)
    
    def update_bullets(self, screen_width, screen_height):
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_out_of_bounds(screen_width, screen_height):
                bullet.active = False
        self.bullets = [b for b in self.bullets if b.active]
    
    def take_damage(self):
        self.active = False
        return self.active
    
    def draw(self, screen):
        if self.active:
            surface = self.get_surface()
            screen.blit(surface, (self.x, self.y))
        for bullet in self.bullets:
            bullet.draw(screen)


def create_ai_tanks(count, config, spawn_positions, color=(255, 0, 0)):
    ai_tanks = []
    for i in range(min(count, len(spawn_positions))):
        x, y = spawn_positions[i]
        ai_tank = AITank(x, y, i + 1, config, color)
        ai_tanks.append(ai_tank)
    return ai_tanks

import pygame
import time
import random
from tank_resources import get_resource_manager
from tank_player import Bullet, TANK_SIZE, BULLET_SIZE, DIRECTION_UP, DIRECTION_DOWN, DIRECTION_LEFT, DIRECTION_RIGHT

class AITank:
    def __init__(self, x, y, config, difficulty=1):
        self.x = x
        self.y = y
        self.config = config
        self.difficulty = difficulty
        self.direction = DIRECTION_DOWN
        base_speed = config['ai']['base_speed']
        self.speed = base_speed + (difficulty - 1) * config['level']['speed_increase']
        self.bullet_speed = config['ai']['bullet_speed']
        self.bullet_cooldown = config['ai']['bullet_cooldown']
        self.turn_interval = config['ai']['turn_interval']
        self.last_shot_time = 0
        self.last_turn_time = 0
        self.rect = pygame.Rect(x, y, TANK_SIZE, TANK_SIZE)
        self.alive = True
        self.bullets = []
        self.resource_manager = get_resource_manager()

    def update(self, game_map, current_time):
        if not self.alive:
            return

        if current_time - self.last_turn_time >= self.turn_interval:
            if random.random() < 0.6:
                self.direction = random.choice([DIRECTION_UP, DIRECTION_DOWN, DIRECTION_LEFT, DIRECTION_RIGHT])
            self.last_turn_time = current_time

        dx, dy = 0, 0
        if self.direction == DIRECTION_UP:
            dy = -self.speed
        elif self.direction == DIRECTION_DOWN:
            dy = self.speed
        elif self.direction == DIRECTION_LEFT:
            dx = -self.speed
        elif self.direction == DIRECTION_RIGHT:
            dx = self.speed

        new_x = self.x + dx
        new_y = self.y + dy
        
        if not self.check_wall_collision(game_map, new_x, new_y):
            self.x = new_x
            self.y = new_y
            self.rect.topleft = (self.x, self.y)
        else:
            self.direction = random.choice([DIRECTION_UP, DIRECTION_DOWN, DIRECTION_LEFT, DIRECTION_RIGHT])

        if random.random() < 0.02:
            self.shoot(current_time)

        self.bullets = [bullet for bullet in self.bullets if bullet.active]
        for bullet in self.bullets:
            bullet.update()
            
            if bullet.x < 0 or bullet.x > 800 or bullet.y < 0 or bullet.y > 600:
                bullet.active = False
            
            tile = game_map.check_collision(bullet.rect)
            if tile:
                if tile.can_destroy():
                    game_map.destroy_tile(tile)
                bullet.active = False

    def shoot(self, current_time):
        if current_time - self.last_shot_time >= self.bullet_cooldown:
            bullet_x = self.x + TANK_SIZE // 2 - BULLET_SIZE // 2
            bullet_y = self.y + TANK_SIZE // 2 - BULLET_SIZE // 2
            self.bullets.append(Bullet(bullet_x, bullet_y, self.direction, self.bullet_speed, self))
            self.last_shot_time = current_time

    def check_wall_collision(self, game_map, new_x, new_y):
        temp_rect = pygame.Rect(new_x, new_y, TANK_SIZE, TANK_SIZE)
        tile = game_map.check_collision(temp_rect)
        if tile and not tile.can_pass():
            return True
        return False

    def take_damage(self):
        self.alive = False

    def render(self, surface):
        if not self.alive:
            return
        
        image = self.resource_manager.load_image('tank_ai')
        if image:
            rotated_image = pygame.transform.rotate(image, -self.direction * 90)
            surface.blit(rotated_image, self.rect.topleft)
        else:
            pygame.draw.rect(surface, (255, 0, 0), self.rect)

        for bullet in self.bullets:
            bullet.render(surface, self.resource_manager)

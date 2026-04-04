import pygame
from tank_war.tank_resources import get_resource_manager
from tank_war.tank_utils import (
    DIRECTION_UP, DIRECTION_RIGHT, DIRECTION_DOWN, DIRECTION_LEFT,
    DIRECTION_VECTORS, rotate_surface, check_rect_collision
)

class Bullet:
    def __init__(self, x, y, direction, speed, owner_id, color=(255, 255, 0)):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.owner_id = owner_id
        self.size = 8
        self.rect = pygame.Rect(x - self.size // 2, y - self.size // 2, self.size, self.size)
        self.active = True
        self._create_surface(color)
    
    def _create_surface(self, color):
        resource_manager = get_resource_manager()
        self.surface = resource_manager.create_bullet_surface(color, self.size)
    
    def update(self):
        dx, dy = DIRECTION_VECTORS[self.direction]
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.rect.x = int(self.x - self.size // 2)
        self.rect.y = int(self.y - self.size // 2)
    
    def is_out_of_bounds(self, screen_width, screen_height):
        return (self.x < 0 or self.x > screen_width or
                self.y < 0 or self.y > screen_height)
    
    def draw(self, screen):
        screen.blit(self.surface, self.rect)


class PlayerTank:
    def __init__(self, x, y, player_num, color, config):
        self.x = x
        self.y = y
        self.player_num = player_num
        self.color = color
        self.size = 40
        self.direction = DIRECTION_UP
        self.speed = config['speed']
        self.bullet_speed = config['bullet_speed']
        self.bullet_cooldown = config['bullet_cooldown']
        self.lives = config['lives']
        self.last_shot_time = 0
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
    
    def move(self, direction, game_map, tanks):
        self.direction = direction
        dx, dy = DIRECTION_VECTORS[direction]
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        new_rect = pygame.Rect(new_x, new_y, self.size, self.size)
        if new_x < 0 or new_x + self.size > game_map.screen_width:
            return
        if new_y < 0 or new_y + self.size > game_map.screen_height:
            return
        obstacle = game_map.check_collision(new_rect)
        if obstacle:
            return
        water = game_map.check_water_collision(new_rect)
        if water:
            return
        for tank in tanks:
            if tank != self and tank.active and check_rect_collision(new_rect, tank.rect):
                return
        self.x = new_x
        self.y = new_y
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
    
    def shoot(self, current_time):
        if current_time - self.last_shot_time >= self.bullet_cooldown:
            bullet_x = self.x + self.size // 2
            bullet_y = self.y + self.size // 2
            dx, dy = DIRECTION_VECTORS[self.direction]
            bullet_x += dx * (self.size // 2)
            bullet_y += dy * (self.size // 2)
            bullet = Bullet(bullet_x, bullet_y, self.direction, 
                          self.bullet_speed, self.player_num, self.color)
            self.bullets.append(bullet)
            self.last_shot_time = current_time
            return True
        return False
    
    def update_bullets(self, screen_width, screen_height):
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_out_of_bounds(screen_width, screen_height):
                bullet.active = False
        self.bullets = [b for b in self.bullets if b.active]
    
    def take_damage(self):
        self.lives -= 1
        if self.lives <= 0:
            self.active = False
        return self.active
    
    def respawn(self, x, y):
        self.x = x
        self.y = y
        self.rect.x = int(x)
        self.rect.y = int(y)
        self.direction = DIRECTION_UP
        self.active = True
    
    def draw(self, screen):
        if self.active:
            surface = self.get_surface()
            screen.blit(surface, (self.x, self.y))
        for bullet in self.bullets:
            bullet.draw(screen)
    
    def handle_input(self, keys, game_map, tanks, current_time):
        if self.player_num == 1:
            if keys[pygame.K_w]:
                self.move(DIRECTION_UP, game_map, tanks)
            elif keys[pygame.K_s]:
                self.move(DIRECTION_DOWN, game_map, tanks)
            elif keys[pygame.K_a]:
                self.move(DIRECTION_LEFT, game_map, tanks)
            elif keys[pygame.K_d]:
                self.move(DIRECTION_RIGHT, game_map, tanks)
            if keys[pygame.K_SPACE]:
                self.shoot(current_time)
        elif self.player_num == 2:
            if keys[pygame.K_UP]:
                self.move(DIRECTION_UP, game_map, tanks)
            elif keys[pygame.K_DOWN]:
                self.move(DIRECTION_DOWN, game_map, tanks)
            elif keys[pygame.K_LEFT]:
                self.move(DIRECTION_LEFT, game_map, tanks)
            elif keys[pygame.K_RIGHT]:
                self.move(DIRECTION_RIGHT, game_map, tanks)
            if keys[pygame.K_RETURN]:
                self.shoot(current_time)

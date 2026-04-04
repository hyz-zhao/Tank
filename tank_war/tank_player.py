import pygame
import time
from tank_resources import get_resource_manager

TANK_SIZE = 40
BULLET_SIZE = 8
DIRECTION_UP = 0
DIRECTION_RIGHT = 1
DIRECTION_DOWN = 2
DIRECTION_LEFT = 3

class Bullet:
    def __init__(self, x, y, direction, speed, owner):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.owner = owner
        self.rect = pygame.Rect(x, y, BULLET_SIZE, BULLET_SIZE)
        self.active = True

    def update(self):
        if self.direction == DIRECTION_UP:
            self.y -= self.speed
        elif self.direction == DIRECTION_DOWN:
            self.y += self.speed
        elif self.direction == DIRECTION_LEFT:
            self.x -= self.speed
        elif self.direction == DIRECTION_RIGHT:
            self.x += self.speed
        
        self.rect.topleft = (self.x, self.y)

    def render(self, surface, resource_manager):
        image = resource_manager.load_image('bullet')
        if image:
            surface.blit(image, self.rect.topleft)
        else:
            pygame.draw.rect(surface, (255, 255, 0), self.rect)

class PlayerTank:
    def __init__(self, x, y, player_num, config):
        self.x = x
        self.y = y
        self.player_num = player_num
        self.config = config
        self.direction = DIRECTION_UP
        self.speed = config['player']['speed']
        self.bullet_speed = config['player']['bullet_speed']
        self.bullet_cooldown = config['player']['bullet_cooldown']
        self.last_shot_time = 0
        self.rect = pygame.Rect(x, y, TANK_SIZE, TANK_SIZE)
        self.alive = True
        self.lives = config['player']['initial_lives']
        self.bullets = []
        self.resource_manager = get_resource_manager()

    def handle_input(self, keys):
        if not self.alive:
            return

        dx, dy = 0, 0
        
        if self.player_num == 1:
            if keys[pygame.K_w]:
                dy = -self.speed
                self.direction = DIRECTION_UP
            elif keys[pygame.K_s]:
                dy = self.speed
                self.direction = DIRECTION_DOWN
            elif keys[pygame.K_a]:
                dx = -self.speed
                self.direction = DIRECTION_LEFT
            elif keys[pygame.K_d]:
                dx = self.speed
                self.direction = DIRECTION_RIGHT
            shoot = keys[pygame.K_SPACE]
        else:
            if keys[pygame.K_UP]:
                dy = -self.speed
                self.direction = DIRECTION_UP
            elif keys[pygame.K_DOWN]:
                dy = self.speed
                self.direction = DIRECTION_DOWN
            elif keys[pygame.K_LEFT]:
                dx = -self.speed
                self.direction = DIRECTION_LEFT
            elif keys[pygame.K_RIGHT]:
                dx = self.speed
                self.direction = DIRECTION_RIGHT
            shoot = keys[pygame.K_RETURN]

        if dx != 0 or dy != 0:
            self.x += dx
            self.y += dy
            self.rect.topleft = (self.x, self.y)

        if shoot:
            self.shoot()

    def shoot(self):
        current_time = time.time() * 1000
        if current_time - self.last_shot_time >= self.bullet_cooldown:
            bullet_x = self.x + TANK_SIZE // 2 - BULLET_SIZE // 2
            bullet_y = self.y + TANK_SIZE // 2 - BULLET_SIZE // 2
            self.bullets.append(Bullet(bullet_x, bullet_y, self.direction, self.bullet_speed, self))
            self.last_shot_time = current_time

    def update(self, game_map):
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

    def check_wall_collision(self, game_map, new_x, new_y):
        temp_rect = pygame.Rect(new_x, new_y, TANK_SIZE, TANK_SIZE)
        tile = game_map.check_collision(temp_rect)
        if tile and not tile.can_pass():
            return True
        return False

    def take_damage(self):
        self.lives -= 1
        if self.lives <= 0:
            self.alive = False

    def render(self, surface):
        if not self.alive:
            return
        
        image_name = f'tank_player{self.player_num}'
        image = self.resource_manager.load_image(image_name)
        if image:
            rotated_image = pygame.transform.rotate(image, -self.direction * 90)
            surface.blit(rotated_image, self.rect.topleft)
        else:
            color = (0, 255, 0) if self.player_num == 1 else (0, 0, 255)
            pygame.draw.rect(surface, color, self.rect)

        for bullet in self.bullets:
            bullet.render(surface, self.resource_manager)

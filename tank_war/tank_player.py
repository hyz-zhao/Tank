"""
tank_player.py - 玩家坦克模块
定义玩家坦克类，实现坦克移动、发射子弹、碰撞后的状态更新逻辑
"""

import pygame
from typing import List, Optional, Tuple
from tank_utils import CollisionDetector, get_direction_vector, clamp_value
from tank_map import GameMap, Obstacle


class Bullet:
    """子弹类"""
    
    def __init__(self, x: int, y: int, direction: int, 
                 speed: int = 6, owner: str = "player"):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = speed
        self.owner = owner
        self.active = True
        self.width = 8
        self.height = 8
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def update(self) -> None:
        """更新子弹位置"""
        dx, dy = get_direction_vector(self.direction)
        self.x += dx * self.speed
        self.y += dy * self.speed
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
    
    def get_rect(self) -> pygame.Rect:
        """获取子弹碰撞矩形"""
        return self.rect
    
    def is_active(self) -> bool:
        """检查子弹是否活跃"""
        return self.active
    
    def deactivate(self) -> None:
        """使子弹失效"""
        self.active = False
    
    def is_out_of_bounds(self, screen_width: int, screen_height: int) -> bool:
        """检查子弹是否超出屏幕边界"""
        return (self.x < 0 or self.x > screen_width or 
                self.y < 0 or self.y > screen_height)
    
    def draw(self, screen: pygame.Surface, 
             bullet_image: Optional[pygame.Surface] = None) -> None:
        """绘制子弹"""
        if bullet_image:
            screen.blit(bullet_image, (int(self.x), int(self.y)))
        else:
            pygame.draw.rect(screen, (255, 255, 0), self.rect)


class Tank:
    """坦克基类"""
    
    DIRECTION_UP = 0
    DIRECTION_RIGHT = 1
    DIRECTION_DOWN = 2
    DIRECTION_LEFT = 3
    
    def __init__(self, x: int, y: int, tank_id: str = "tank"):
        self.x = x
        self.y = y
        self.tank_id = tank_id
        self.direction = self.DIRECTION_UP
        self.speed = 3
        self.width = 32
        self.height = 32
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.active = True
        self.bullets: List[Bullet] = []
        self.bullet_cooldown = 500
        self.last_shot_time = 0
        self.max_bullets = 1
        self.bullet_speed = 6
        self.color = (128, 128, 128)
    
    def get_rect(self) -> pygame.Rect:
        """获取坦克碰撞矩形"""
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        return self.rect
    
    def move(self, direction: int, game_map: GameMap) -> bool:
        """移动坦克，返回是否成功移动"""
        self.direction = direction
        dx, dy = get_direction_vector(direction)
        
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        
        # 创建新的碰撞矩形
        new_rect = pygame.Rect(new_x, new_y, self.width, self.height)
        
        # 检查边界和障碍物碰撞
        if game_map.is_valid_position(new_rect):
            self.x = new_x
            self.y = new_y
            return True
        return False
    
    def can_shoot(self) -> bool:
        """检查是否可以射击"""
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time < self.bullet_cooldown:
            return False
        
        active_bullets = sum(1 for b in self.bullets if b.is_active())
        return active_bullets < self.max_bullets
    
    def shoot(self) -> Optional[Bullet]:
        """发射子弹"""
        if not self.can_shoot():
            return None
        
        self.last_shot_time = pygame.time.get_ticks()
        
        # 计算子弹发射位置（坦克前方中心）
        dx, dy = get_direction_vector(self.direction)
        bullet_x = self.x + self.width // 2 - 4 + dx * (self.width // 2)
        bullet_y = self.y + self.height // 2 - 4 + dy * (self.height // 2)
        
        bullet = Bullet(bullet_x, bullet_y, self.direction, 
                       self.bullet_speed, self.tank_id)
        self.bullets.append(bullet)
        return bullet
    
    def update_bullets(self, screen_width: int, screen_height: int) -> None:
        """更新所有子弹"""
        for bullet in self.bullets:
            if bullet.is_active():
                bullet.update()
                if bullet.is_out_of_bounds(screen_width, screen_height):
                    bullet.deactivate()
    
    def remove_inactive_bullets(self) -> None:
        """移除失效的子弹"""
        self.bullets = [b for b in self.bullets if b.is_active()]
    
    def get_active_bullets(self) -> List[Bullet]:
        """获取所有活跃的子弹"""
        return [b for b in self.bullets if b.is_active()]
    
    def is_active(self) -> bool:
        """检查坦克是否活跃"""
        return self.active
    
    def destroy(self) -> None:
        """摧毁坦克"""
        self.active = False
    
    def draw(self, screen: pygame.Surface, 
             tank_image: Optional[pygame.Surface] = None) -> None:
        """绘制坦克"""
        if not self.active:
            return
        
        if tank_image:
            # 根据方向旋转图片
            rotated_image = pygame.transform.rotate(tank_image, 
                                                     -self.direction * 90)
            rect = rotated_image.get_rect(center=(self.x + self.width // 2, 
                                                   self.y + self.height // 2))
            screen.blit(rotated_image, rect)
        else:
            pygame.draw.rect(screen, self.color, self.get_rect())
            # 绘制炮管
            dx, dy = get_direction_vector(self.direction)
            barrel_end_x = self.x + self.width // 2 + dx * 20
            barrel_end_y = self.y + self.height // 2 + dy * 20
            pygame.draw.line(screen, (0, 0, 0),
                           (self.x + self.width // 2, self.y + self.height // 2),
                           (barrel_end_x, barrel_end_y), 4)


class PlayerTank(Tank):
    """玩家坦克类"""
    
    def __init__(self, x: int, y: int, player_id: int = 1):
        super().__init__(x, y, f"player{player_id}")
        self.player_id = player_id
        self.lives = 3
        self.score = 0
        self.max_bullets = 2
        
        if player_id == 1:
            self.color = (0, 255, 0)  # 绿色
        else:
            self.color = (255, 255, 0)  # 黄色
    
    def handle_input(self, keys: pygame.key.ScancodeWrapper, 
                     game_map: GameMap) -> bool:
        """处理玩家输入，返回是否发射了子弹"""
        moved = False
        shot = False
        
        if self.player_id == 1:
            # 玩家1: WASD移动，空格射击
            if keys[pygame.K_w]:
                moved = self.move(self.DIRECTION_UP, game_map) or moved
            if keys[pygame.K_s]:
                moved = self.move(self.DIRECTION_DOWN, game_map) or moved
            if keys[pygame.K_a]:
                moved = self.move(self.DIRECTION_LEFT, game_map) or moved
            if keys[pygame.K_d]:
                moved = self.move(self.DIRECTION_RIGHT, game_map) or moved
            if keys[pygame.K_SPACE]:
                bullet = self.shoot()
                shot = bullet is not None
        else:
            # 玩家2: 方向键移动，回车射击
            if keys[pygame.K_UP]:
                moved = self.move(self.DIRECTION_UP, game_map) or moved
            if keys[pygame.K_DOWN]:
                moved = self.move(self.DIRECTION_DOWN, game_map) or moved
            if keys[pygame.K_LEFT]:
                moved = self.move(self.DIRECTION_LEFT, game_map) or moved
            if keys[pygame.K_RIGHT]:
                moved = self.move(self.DIRECTION_RIGHT, game_map) or moved
            if keys[pygame.K_RETURN]:
                bullet = self.shoot()
                shot = bullet is not None
        
        return shot
    
    def take_damage(self) -> bool:
        """受到伤害，返回是否还有生命"""
        self.lives -= 1
        if self.lives <= 0:
            self.destroy()
            return False
        return True
    
    def respawn(self, x: int, y: int) -> None:
        """复活坦克"""
        self.x = x
        self.y = y
        self.active = True
        self.direction = self.DIRECTION_UP
        self.bullets.clear()
    
    def get_lives(self) -> int:
        """获取剩余生命数"""
        return self.lives
    
    def add_score(self, points: int) -> None:
        """增加得分"""
        self.score += points
    
    def get_score(self) -> int:
        """获取当前得分"""
        return self.score


class TankManager:
    """坦克管理器类"""
    
    def __init__(self):
        self.players: List[PlayerTank] = []
        self.all_bullets: List[Bullet] = []
    
    def add_player(self, player_tank: PlayerTank) -> None:
        """添加玩家坦克"""
        self.players.append(player_tank)
    
    def remove_player(self, player_tank: PlayerTank) -> None:
        """移除玩家坦克"""
        if player_tank in self.players:
            self.players.remove(player_tank)
    
    def get_all_players(self) -> List[PlayerTank]:
        """获取所有玩家坦克"""
        return self.players
    
    def get_active_players(self) -> List[PlayerTank]:
        """获取所有活跃的玩家坦克"""
        return [p for p in self.players if p.is_active()]
    
    def update_all(self, screen_width: int, screen_height: int) -> None:
        """更新所有坦克"""
        self.all_bullets.clear()
        
        for player in self.players:
            if player.is_active():
                player.update_bullets(screen_width, screen_height)
                player.remove_inactive_bullets()
                self.all_bullets.extend(player.get_active_bullets())
    
    def get_all_bullets(self) -> List[Bullet]:
        """获取所有子弹"""
        return self.all_bullets
    
    def check_bullet_collisions(self, game_map: GameMap) -> List[Tuple[Bullet, Obstacle]]:
        """检查子弹与障碍物的碰撞"""
        collisions = []
        
        for bullet in self.all_bullets:
            if not bullet.is_active():
                continue
            
            obstacle = game_map.check_collision(bullet.get_rect())
            if obstacle:
                collisions.append((bullet, obstacle))
                bullet.deactivate()
        
        return collisions
    
    def draw_all(self, screen: pygame.Surface,
                 player1_image: Optional[pygame.Surface] = None,
                 player2_image: Optional[pygame.Surface] = None) -> None:
        """绘制所有坦克"""
        for player in self.players:
            if player.player_id == 1:
                player.draw(screen, player1_image)
            else:
                player.draw(screen, player2_image)
        
        # 绘制所有子弹
        for bullet in self.all_bullets:
            bullet.draw(screen)
    
    def reset_all(self, spawn_points: List[Tuple[int, int]]) -> None:
        """重置所有坦克"""
        for i, player in enumerate(self.players):
            if i < len(spawn_points):
                player.respawn(spawn_points[i][0], spawn_points[i][1])
            player.lives = 3
            player.score = 0

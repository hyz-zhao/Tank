"""
tank_map.py - 地图模块
实现随机地图生成、障碍物渲染、地图碰撞区域检测逻辑
"""

import random
import pygame
from typing import List, Tuple, Optional
from enum import Enum


class ObstacleType(Enum):
    """障碍物类型枚举"""
    EMPTY = 0
    BRICK = 1
    STEEL = 2
    WATER = 3


class Obstacle:
    """障碍物类"""
    
    TILE_SIZE = 32
    
    def __init__(self, x: int, y: int, obstacle_type: ObstacleType):
        self.x = x
        self.y = y
        self.type = obstacle_type
        self.rect = pygame.Rect(x, y, self.TILE_SIZE, self.TILE_SIZE)
        self.destroyed = False
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return self.rect
    
    def is_destructible(self) -> bool:
        """是否可摧毁"""
        return self.type == ObstacleType.BRICK
    
    def is_passable(self) -> bool:
        """是否可通行"""
        return self.type == ObstacleType.EMPTY
    
    def is_water(self) -> bool:
        """是否是水域"""
        return self.type == ObstacleType.WATER
    
    def destroy(self) -> bool:
        """摧毁障碍物，返回是否成功摧毁"""
        if self.is_destructible():
            self.destroyed = True
            return True
        return False
    
    def is_destroyed(self) -> bool:
        """检查是否已被摧毁"""
        return self.destroyed
    
    def draw(self, screen: pygame.Surface, 
             brick_image: Optional[pygame.Surface] = None,
             steel_image: Optional[pygame.Surface] = None,
             water_image: Optional[pygame.Surface] = None) -> None:
        """绘制障碍物"""
        if self.destroyed:
            return
        
        if self.type == ObstacleType.BRICK:
            if brick_image:
                screen.blit(brick_image, (self.x, self.y))
            else:
                pygame.draw.rect(screen, (139, 69, 19), self.rect)
        elif self.type == ObstacleType.STEEL:
            if steel_image:
                screen.blit(steel_image, (self.x, self.y))
            else:
                pygame.draw.rect(screen, (128, 128, 128), self.rect)
        elif self.type == ObstacleType.WATER:
            if water_image:
                screen.blit(water_image, (self.x, self.y))
            else:
                pygame.draw.rect(screen, (0, 105, 148), self.rect)


class GameMap:
    """游戏地图类"""
    
    TILE_SIZE = 32
    MAP_WIDTH = 26
    MAP_HEIGHT = 26
    
    def __init__(self, screen_width: int = 832, screen_height: int = 832):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.obstacles: List[Obstacle] = []
        self.grid: List[List[ObstacleType]] = []
        self.generate_map()
    
    def generate_map(self) -> None:
        """生成随机地图"""
        self.obstacles.clear()
        self.grid = [[ObstacleType.EMPTY for _ in range(self.MAP_WIDTH)] 
                     for _ in range(self.MAP_HEIGHT)]
        
        # 生成边界墙
        self._generate_border()
        
        # 随机生成内部障碍物
        self._generate_random_obstacles()
        
        # 创建障碍物对象
        self._create_obstacles()
    
    def _generate_border(self) -> None:
        """生成地图边界"""
        for x in range(self.MAP_WIDTH):
            self.grid[0][x] = ObstacleType.STEEL
            self.grid[self.MAP_HEIGHT - 1][x] = ObstacleType.STEEL
        
        for y in range(self.MAP_HEIGHT):
            self.grid[y][0] = ObstacleType.STEEL
            self.grid[y][self.MAP_WIDTH - 1] = ObstacleType.STEEL
    
    def _generate_random_obstacles(self) -> None:
        """随机生成内部障碍物"""
        # 定义障碍物生成概率
        brick_prob = 0.15
        steel_prob = 0.05
        water_prob = 0.05
        
        for y in range(2, self.MAP_HEIGHT - 2):
            for x in range(2, self.MAP_WIDTH - 2):
                # 跳过玩家出生区域
                if (x < 6 and y < 6) or (x > self.MAP_WIDTH - 7 and y < 6):
                    continue
                
                rand = random.random()
                if rand < brick_prob:
                    self.grid[y][x] = ObstacleType.BRICK
                elif rand < brick_prob + steel_prob:
                    self.grid[y][x] = ObstacleType.STEEL
                elif rand < brick_prob + steel_prob + water_prob:
                    self.grid[y][x] = ObstacleType.WATER
    
    def _create_obstacles(self) -> None:
        """根据网格创建障碍物对象"""
        for y in range(self.MAP_HEIGHT):
            for x in range(self.MAP_WIDTH):
                if self.grid[y][x] != ObstacleType.EMPTY:
                    pixel_x = x * self.TILE_SIZE
                    pixel_y = y * self.TILE_SIZE
                    obstacle = Obstacle(pixel_x, pixel_y, self.grid[y][x])
                    self.obstacles.append(obstacle)
    
    def get_collision_rects(self, include_water: bool = True) -> List[pygame.Rect]:
        """获取所有碰撞矩形"""
        rects = []
        for obstacle in self.obstacles:
            if not obstacle.is_destroyed():
                if include_water or not obstacle.is_water():
                    rects.append(obstacle.get_rect())
        return rects
    
    def get_destructible_obstacles(self) -> List[Obstacle]:
        """获取可摧毁的障碍物"""
        return [obs for obs in self.obstacles 
                if obs.is_destructible() and not obs.is_destroyed()]
    
    def check_collision(self, rect: pygame.Rect) -> Optional[Obstacle]:
        """检测与地图障碍物的碰撞"""
        for obstacle in self.obstacles:
            if not obstacle.is_destroyed() and obstacle.get_rect().colliderect(rect):
                return obstacle
        return None
    
    def check_collision_with_water(self, rect: pygame.Rect) -> bool:
        """检测是否与水域碰撞"""
        for obstacle in self.obstacles:
            if (obstacle.is_water() and not obstacle.is_destroyed() and 
                obstacle.get_rect().colliderect(rect)):
                return True
        return False
    
    def destroy_obstacle_at(self, x: int, y: int) -> bool:
        """在指定位置摧毁障碍物"""
        for obstacle in self.obstacles:
            if (not obstacle.is_destroyed() and 
                obstacle.get_rect().collidepoint(x, y)):
                return obstacle.destroy()
        return False
    
    def get_obstacle_at(self, x: int, y: int) -> Optional[Obstacle]:
        """获取指定位置的障碍物"""
        for obstacle in self.obstacles:
            if obstacle.get_rect().collidepoint(x, y):
                return obstacle
        return None
    
    def is_valid_position(self, rect: pygame.Rect) -> bool:
        """检查位置是否有效（不与障碍物碰撞）"""
        # 检查是否在地图范围内
        if (rect.left < 0 or rect.right > self.screen_width or
            rect.top < 0 or rect.bottom > self.screen_height):
            return False
        
        # 检查是否与障碍物碰撞
        return self.check_collision(rect) is None
    
    def draw(self, screen: pygame.Surface,
             brick_image: Optional[pygame.Surface] = None,
             steel_image: Optional[pygame.Surface] = None,
             water_image: Optional[pygame.Surface] = None) -> None:
        """绘制地图"""
        for obstacle in self.obstacles:
            obstacle.draw(screen, brick_image, steel_image, water_image)
    
    def get_player1_spawn(self) -> Tuple[int, int]:
        """获取玩家1出生点"""
        return (self.TILE_SIZE * 2, self.TILE_SIZE * 2)
    
    def get_player2_spawn(self) -> Tuple[int, int]:
        """获取玩家2出生点"""
        return ((self.MAP_WIDTH - 3) * self.TILE_SIZE, self.TILE_SIZE * 2)
    
    def get_enemy_spawn_points(self) -> List[Tuple[int, int]]:
        """获取敌人出生点列表"""
        spawns = [
            (self.TILE_SIZE * 6, self.TILE_SIZE * 2),
            (self.TILE_SIZE * 12, self.TILE_SIZE * 2),
            (self.TILE_SIZE * 18, self.TILE_SIZE * 2),
            (self.TILE_SIZE * 9, self.TILE_SIZE * 4),
            (self.TILE_SIZE * 15, self.TILE_SIZE * 4),
        ]
        return spawns
    
    def reset(self) -> None:
        """重置地图"""
        self.generate_map()


class MapEditor:
    """地图编辑器类（用于创建固定地图）"""
    
    def __init__(self, game_map: GameMap):
        self.game_map = game_map
    
    def clear_obstacles(self) -> None:
        """清除所有障碍物"""
        self.game_map.obstacles.clear()
        self.game_map.grid = [[ObstacleType.EMPTY for _ in range(self.game_map.MAP_WIDTH)] 
                              for _ in range(self.game_map.MAP_HEIGHT)]
    
    def add_obstacle(self, grid_x: int, grid_y: int, 
                     obstacle_type: ObstacleType) -> None:
        """在指定网格位置添加障碍物"""
        if 0 <= grid_x < self.game_map.MAP_WIDTH and 0 <= grid_y < self.game_map.MAP_HEIGHT:
            pixel_x = grid_x * self.game_map.TILE_SIZE
            pixel_y = grid_y * self.game_map.TILE_SIZE
            obstacle = Obstacle(pixel_x, pixel_y, obstacle_type)
            self.game_map.obstacles.append(obstacle)
            self.game_map.grid[grid_y][grid_x] = obstacle_type
    
    def remove_obstacle(self, grid_x: int, grid_y: int) -> None:
        """移除指定网格位置的障碍物"""
        pixel_x = grid_x * self.game_map.TILE_SIZE
        pixel_y = grid_y * self.game_map.TILE_SIZE
        
        for obstacle in self.game_map.obstacles:
            if obstacle.get_rect().collidepoint(pixel_x, pixel_y):
                obstacle.destroy()
                self.game_map.grid[grid_y][grid_x] = ObstacleType.EMPTY
                break

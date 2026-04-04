"""
tank_utils.py - 通用工具模块
提供碰撞检测算法、得分计算、文件读写（得分记录）、配置解析等通用功能
"""

import os
import pygame
from typing import Tuple, List, Dict, Any, Optional


class CollisionDetector:
    """碰撞检测器类"""
    
    @staticmethod
    def check_rect_collision(rect1: pygame.Rect, rect2: pygame.Rect) -> bool:
        """检测两个矩形是否碰撞"""
        return rect1.colliderect(rect2)
    
    @staticmethod
    def check_circle_collision(pos1: Tuple[int, int], radius1: int,
                              pos2: Tuple[int, int], radius2: int) -> bool:
        """检测两个圆形是否碰撞"""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        distance = (dx ** 2 + dy ** 2) ** 0.5
        return distance < (radius1 + radius2)
    
    @staticmethod
    def check_tank_obstacle_collision(tank_rect: pygame.Rect, 
                                       obstacles: List[pygame.Rect]) -> bool:
        """检测坦克与障碍物碰撞"""
        for obstacle in obstacles:
            if tank_rect.colliderect(obstacle):
                return True
        return False
    
    @staticmethod
    def check_bullet_collision(bullet_rect: pygame.Rect, 
                                target_rects: List[Tuple[pygame.Rect, Any]]) -> Optional[Any]:
        """检测子弹与目标碰撞，返回碰撞的目标对象"""
        for rect, target in target_rects:
            if bullet_rect.colliderect(rect):
                return target
        return None


class ScoreManager:
    """得分管理器类"""
    
    SCORE_ENEMY_TANK = 100
    SCORE_BRICK_WALL = 10
    
    def __init__(self):
        self.current_score = 0
        self.high_score = 0
        self.score_file_path = os.path.join(
            os.path.dirname(__file__), 'data', 'high_score.txt'
        )
        self.load_high_score()
    
    def add_score(self, points: int) -> None:
        """增加得分"""
        self.current_score += points
        if self.current_score > self.high_score:
            self.high_score = self.current_score
    
    def get_score_for_enemy(self) -> int:
        """获取摧毁敌人坦克的得分"""
        return self.SCORE_ENEMY_TANK
    
    def get_score_for_brick(self) -> int:
        """获取摧毁砖墙的得分"""
        return self.SCORE_BRICK_WALL
    
    def destroy_enemy(self) -> None:
        """摧毁敌人坦克，增加得分"""
        self.add_score(self.SCORE_ENEMY_TANK)
    
    def destroy_brick(self) -> None:
        """摧毁砖墙，增加得分"""
        self.add_score(self.SCORE_BRICK_WALL)
    
    def get_current_score(self) -> int:
        """获取当前得分"""
        return self.current_score
    
    def get_high_score(self) -> int:
        """获取历史最高得分"""
        return self.high_score
    
    def reset_score(self) -> None:
        """重置当前得分"""
        self.current_score = 0
    
    def load_high_score(self) -> None:
        """从文件加载历史最高得分"""
        try:
            if os.path.exists(self.score_file_path):
                with open(self.score_file_path, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        self.high_score = int(content)
        except (FileNotFoundError, ValueError, IOError):
            self.high_score = 0
    
    def save_high_score(self) -> None:
        """保存历史最高得分到文件"""
        try:
            os.makedirs(os.path.dirname(self.score_file_path), exist_ok=True)
            with open(self.score_file_path, 'w', encoding='utf-8') as f:
                f.write(str(self.high_score))
        except IOError:
            pass


class FileManager:
    """文件管理器类"""
    
    @staticmethod
    def read_text_file(file_path: str) -> str:
        """读取文本文件内容"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return ""
        except IOError:
            return ""
    
    @staticmethod
    def write_text_file(file_path: str, content: str) -> bool:
        """写入文本文件"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except IOError:
            return False
    
    @staticmethod
    def file_exists(file_path: str) -> bool:
        """检查文件是否存在"""
        return os.path.exists(file_path)
    
    @staticmethod
    def ensure_dir(dir_path: str) -> None:
        """确保目录存在"""
        os.makedirs(dir_path, exist_ok=True)


class ConfigParser:
    """配置解析器类"""
    
    @staticmethod
    def parse_yaml_simple(content: str) -> Dict[str, Any]:
        """简单YAML解析器（不支持嵌套结构）"""
        config = {}
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                # 尝试转换为数值
                try:
                    if '.' in value:
                        value = float(value)
                    else:
                        value = int(value)
                except ValueError:
                    # 保留字符串
                    pass
                
                config[key] = value
        
        return config
    
    @staticmethod
    def get_config_value(config: Dict[str, Any], key: str, 
                         default: Any = None) -> Any:
        """获取配置值，如果不存在返回默认值"""
        return config.get(key, default)


class GameTimer:
    """游戏计时器类"""
    
    def __init__(self):
        self.start_time = 0
        self.paused_time = 0
        self.is_paused = False
    
    def start(self) -> None:
        """开始计时"""
        self.start_time = pygame.time.get_ticks()
        self.paused_time = 0
        self.is_paused = False
    
    def pause(self) -> None:
        """暂停计时"""
        if not self.is_paused:
            self.paused_time = pygame.time.get_ticks()
            self.is_paused = True
    
    def resume(self) -> None:
        """恢复计时"""
        if self.is_paused:
            pause_duration = pygame.time.get_ticks() - self.paused_time
            self.start_time += pause_duration
            self.is_paused = False
    
    def get_elapsed_time(self) -> int:
        """获取经过的时间（毫秒）"""
        if self.is_paused:
            return self.paused_time - self.start_time
        return pygame.time.get_ticks() - self.start_time
    
    def get_elapsed_seconds(self) -> float:
        """获取经过的时间（秒）"""
        return self.get_elapsed_time() / 1000.0


def clamp_value(value: int, min_val: int, max_val: int) -> int:
    """将值限制在指定范围内"""
    return max(min_val, min(max_val, value))


def get_direction_vector(direction: int) -> Tuple[int, int]:
    """获取方向向量 (0:上, 1:右, 2:下, 3:左)"""
    directions = [
        (0, -1),  # 上
        (1, 0),   # 右
        (0, 1),   # 下
        (-1, 0)   # 左
    ]
    return directions[direction % 4]


def rotate_surface(surface: pygame.Surface, angle: int) -> pygame.Surface:
    """旋转Surface，保持中心点不变"""
    return pygame.transform.rotate(surface, -angle)

"""
tank_ai.py - AI坦克模块
定义AI坦克类，实现AI自动移动、转向、发射子弹的逻辑，支持难度调节
"""

import random
import pygame
from typing import List, Optional, Tuple
from tank_player import Tank, Bullet
from tank_map import GameMap
from tank_utils import get_direction_vector


class AITank(Tank):
    """AI坦克类"""
    
    def __init__(self, x: int, y: int, ai_id: int = 0, difficulty: int = 1):
        super().__init__(x, y, f"ai_{ai_id}")
        self.ai_id = ai_id
        self.difficulty = difficulty
        self.color = (255, 0, 0)  # 红色
        
        # AI行为参数
        self.move_timer = 0
        self.move_interval = 1000
        self.shoot_chance = 0.3
        self.direction_change_chance = 0.3
        
        self._apply_difficulty_settings()
        
        # 移动状态
        self.current_move_time = 0
        self.move_duration = 500
        self.is_moving = False
        
        # 随机种子
        random.seed()
    
    def _apply_difficulty_settings(self) -> None:
        """应用难度设置"""
        if self.difficulty == 1:
            self.speed = 2
            self.move_interval = 1200
            self.shoot_chance = 0.2
            self.direction_change_chance = 0.4
            self.bullet_cooldown = 800
            self.max_bullets = 1
        elif self.difficulty == 2:
            self.speed = 3
            self.move_interval = 800
            self.shoot_chance = 0.35
            self.direction_change_chance = 0.25
            self.bullet_cooldown = 600
            self.max_bullets = 1
        else:  # difficulty 3
            self.speed = 4
            self.move_interval = 500
            self.shoot_chance = 0.5
            self.direction_change_chance = 0.15
            self.bullet_cooldown = 400
            self.max_bullets = 2
    
    def update_ai(self, delta_time: int, game_map: GameMap, 
                  player_tanks: List[Tank]) -> None:
        """更新AI行为"""
        if not self.active:
            return
        
        self.move_timer += delta_time
        
        # 随机转向
        if random.random() < self.direction_change_chance:
            self._random_change_direction()
        
        # 按间隔移动
        if self.move_timer >= self.move_interval:
            self.move_timer = 0
            self._decide_movement(game_map, player_tanks)
        
        # 尝试射击
        if random.random() < self.shoot_chance:
            self.shoot()
    
    def _random_change_direction(self) -> None:
        """随机改变方向"""
        new_direction = random.randint(0, 3)
        self.direction = new_direction
    
    def _decide_movement(self, game_map: GameMap, 
                         player_tanks: List[Tank]) -> None:
        """决定移动策略"""
        # 根据难度决定策略
        if self.difficulty >= 2 and player_tanks:
            # 高级AI：尝试朝向玩家
            self._move_towards_player(game_map, player_tanks)
        else:
            # 低级AI：随机移动
            self._random_move(game_map)
    
    def _random_move(self, game_map: GameMap) -> None:
        """随机移动"""
        directions = [0, 1, 2, 3]
        random.shuffle(directions)
        
        for direction in directions:
            if self.move(direction, game_map):
                return
    
    def _move_towards_player(self, game_map: GameMap, 
                             player_tanks: List[Tank]) -> None:
        """朝向最近的玩家移动"""
        # 找到最近的活跃玩家
        nearest_player = None
        min_distance = float('inf')
        
        for player in player_tanks:
            if player.is_active():
                distance = ((self.x - player.x) ** 2 + 
                           (self.y - player.y) ** 2) ** 0.5
                if distance < min_distance:
                    min_distance = distance
                    nearest_player = player
        
        if nearest_player is None:
            self._random_move(game_map)
            return
        
        # 计算朝向玩家的方向
        dx = nearest_player.x - self.x
        dy = nearest_player.y - self.y
        
        # 优先选择距离较大的轴
        preferred_directions = []
        if abs(dx) > abs(dy):
            # 水平方向优先
            preferred_directions.append(1 if dx > 0 else 3)  # 右或左
            preferred_directions.append(2 if dy > 0 else 0)  # 下或上
        else:
            # 垂直方向优先
            preferred_directions.append(2 if dy > 0 else 0)  # 下或上
            preferred_directions.append(1 if dx > 0 else 3)  # 右或左
        
        # 添加其他方向
        for d in range(4):
            if d not in preferred_directions:
                preferred_directions.append(d)
        
        # 尝试按优先级移动
        for direction in preferred_directions:
            if self.move(direction, game_map):
                return
        
        # 如果都无法移动，随机转向
        self._random_change_direction()
    
    def set_difficulty(self, difficulty: int) -> None:
        """设置AI难度"""
        self.difficulty = difficulty
        self._apply_difficulty_settings()


class AIManager:
    """AI管理器类"""
    
    def __init__(self):
        self.ai_tanks: List[AITank] = []
        self.difficulty = 1
        self.max_ai_count = 3
        self.spawn_points: List[Tuple[int, int]] = []
        self.respawn_timer = 0
        self.respawn_interval = 3000
    
    def set_spawn_points(self, spawn_points: List[Tuple[int, int]]) -> None:
        """设置AI出生点"""
        self.spawn_points = spawn_points
    
    def set_difficulty(self, difficulty: int) -> None:
        """设置AI难度"""
        self.difficulty = clamp_value(difficulty, 1, 3)
        for ai_tank in self.ai_tanks:
            ai_tank.set_difficulty(self.difficulty)
    
    def set_max_ai_count(self, count: int) -> None:
        """设置最大AI数量"""
        self.max_ai_count = max(1, count)
    
    def spawn_ai(self, x: int, y: int) -> AITank:
        """生成AI坦克"""
        ai_id = len(self.ai_tanks)
        ai_tank = AITank(x, y, ai_id, self.difficulty)
        self.ai_tanks.append(ai_tank)
        return ai_tank
    
    def spawn_ai_at_spawn_point(self, spawn_index: int) -> Optional[AITank]:
        """在指定出生点生成AI"""
        if spawn_index < len(self.spawn_points):
            x, y = self.spawn_points[spawn_index]
            return self.spawn_ai(x, y)
        return None
    
    def spawn_initial_ai(self) -> None:
        """生成初始AI"""
        for i in range(min(self.max_ai_count, len(self.spawn_points))):
            self.spawn_ai_at_spawn_point(i)
    
    def remove_destroyed_ai(self) -> None:
        """移除被摧毁的AI"""
        self.ai_tanks = [ai for ai in self.ai_tanks if ai.is_active()]
    
    def update_all(self, delta_time: int, game_map: GameMap, 
                   player_tanks: List[Tank], screen_width: int, 
                   screen_height: int) -> None:
        """更新所有AI"""
        for ai_tank in self.ai_tanks:
            if ai_tank.is_active():
                ai_tank.update_ai(delta_time, game_map, player_tanks)
                ai_tank.update_bullets(screen_width, screen_height)
                ai_tank.remove_inactive_bullets()
    
    def get_all_ai(self) -> List[AITank]:
        """获取所有AI坦克"""
        return self.ai_tanks
    
    def get_active_ai(self) -> List[AITank]:
        """获取所有活跃的AI坦克"""
        return [ai for ai in self.ai_tanks if ai.is_active()]
    
    def get_all_bullets(self) -> List[Bullet]:
        """获取所有AI的子弹"""
        bullets = []
        for ai in self.ai_tanks:
            bullets.extend(ai.get_active_bullets())
        return bullets
    
    def check_respawn(self, delta_time: int) -> Optional[AITank]:
        """检查是否需要重生AI"""
        self.respawn_timer += delta_time
        
        if self.respawn_timer >= self.respawn_interval:
            active_count = len(self.get_active_ai())
            if active_count < self.max_ai_count:
                self.respawn_timer = 0
                # 找到一个可用的出生点
                for i, spawn_point in enumerate(self.spawn_points):
                    # 检查该位置是否被占用
                    spawn_rect = pygame.Rect(spawn_point[0], spawn_point[1], 32, 32)
                    occupied = False
                    for ai in self.ai_tanks:
                        if ai.is_active() and ai.get_rect().colliderect(spawn_rect):
                            occupied = True
                            break
                    if not occupied:
                        return self.spawn_ai_at_spawn_point(i)
        return None
    
    def draw_all(self, screen: pygame.Surface,
                 ai_image: Optional[pygame.Surface] = None) -> None:
        """绘制所有AI坦克"""
        for ai_tank in self.ai_tanks:
            ai_tank.draw(screen, ai_image)
            # 绘制AI子弹
            for bullet in ai_tank.get_active_bullets():
                bullet.draw(screen)
    
    def reset_all(self) -> None:
        """重置所有AI"""
        self.ai_tanks.clear()
        self.respawn_timer = 0
        self.spawn_initial_ai()
    
    def are_all_destroyed(self) -> bool:
        """检查是否所有AI都被摧毁"""
        return len(self.get_active_ai()) == 0


def clamp_value(value: int, min_val: int, max_val: int) -> int:
    """将值限制在指定范围内"""
    return max(min_val, min(max_val, value))

"""
create_resources.py - 资源创建脚本
用于生成默认的游戏资源文件
"""

import os
import pygame


def create_default_resources():
    """创建默认资源文件"""
    pygame.init()
    
    base_dir = os.path.dirname(__file__)
    images_dir = os.path.join(base_dir, 'resources', 'images')
    sounds_dir = os.path.join(base_dir, 'resources', 'sounds')
    
    # 确保目录存在
    os.makedirs(images_dir, exist_ok=True)
    os.makedirs(sounds_dir, exist_ok=True)
    
    # 玩家1坦克（绿色）
    player1_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(player1_surface, (0, 200, 0), (4, 4, 24, 24))
    pygame.draw.rect(player1_surface, (0, 255, 0), (14, 0, 4, 10))
    pygame.draw.rect(player1_surface, (0, 100, 0), (10, 10, 12, 12))
    
    # 玩家2坦克（黄色）
    player2_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(player2_surface, (200, 200, 0), (4, 4, 24, 24))
    pygame.draw.rect(player2_surface, (255, 255, 0), (14, 0, 4, 10))
    pygame.draw.rect(player2_surface, (100, 100, 0), (10, 10, 12, 12))
    
    # 敌人坦克（红色）
    enemy_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(enemy_surface, (200, 0, 0), (4, 4, 24, 24))
    pygame.draw.rect(enemy_surface, (255, 0, 0), (14, 0, 4, 10))
    pygame.draw.rect(enemy_surface, (100, 0, 0), (10, 10, 12, 12))
    
    # 子弹
    bullet_surface = pygame.Surface((8, 8), pygame.SRCALPHA)
    pygame.draw.circle(bullet_surface, (255, 255, 0), (4, 4), 3)
    
    # 砖墙
    brick_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(brick_surface, (139, 69, 19), (0, 0, 32, 32))
    pygame.draw.rect(brick_surface, (160, 82, 45), (2, 2, 28, 28))
    
    # 钢墙
    steel_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(steel_surface, (128, 128, 128), (0, 0, 32, 32))
    pygame.draw.rect(steel_surface, (192, 192, 192), (2, 2, 28, 28))
    pygame.draw.line(steel_surface, (64, 64, 64), (0, 0), (32, 32), 2)
    
    # 水域
    water_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(water_surface, (0, 105, 148), (0, 0, 32, 32))
    pygame.draw.rect(water_surface, (0, 149, 182), (4, 4, 24, 24))
    
    # 基础坦克（legacy）
    legacy_surface = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.rect(legacy_surface, (100, 100, 100), (4, 4, 24, 24))
    pygame.draw.rect(legacy_surface, (150, 150, 150), (14, 0, 4, 10))
    
    # 保存图片
    images = {
        'img_tank_player1.png': player1_surface,
        'img_tank_player2.png': player2_surface,
        'img_tank_enemy.png': enemy_surface,
        'img_bullet.png': bullet_surface,
        'img_brick_wall.png': brick_surface,
        'img_steel_wall.png': steel_surface,
        'img_water.png': water_surface,
        'legacy_tank.png': legacy_surface
    }
    
    for filename, surface in images.items():
        filepath = os.path.join(images_dir, filename)
        if not os.path.exists(filepath):
            pygame.image.save(surface, filepath)
            print(f"创建图片: {filepath}")
        else:
            print(f"图片已存在: {filepath}")
    
    print("\n资源创建完成!")
    pygame.quit()


if __name__ == "__main__":
    create_default_resources()

"""
tank_resources.py - 资源管理模块
负责读取本地图片、音效、配置文件，提供资源调用接口，统一管理资源释放
"""

import os
import pygame
from typing import Dict, Optional, Any
from tank_utils import ConfigParser, FileManager


class ResourceManager:
    """资源管理器类"""
    
    # 资源路径常量
    BASE_DIR = os.path.dirname(__file__)
    RESOURCES_DIR = os.path.join(BASE_DIR, 'resources')
    IMAGES_DIR = os.path.join(RESOURCES_DIR, 'images')
    SOUNDS_DIR = os.path.join(RESOURCES_DIR, 'sounds')
    CONFIG_DIR = os.path.join(RESOURCES_DIR, 'config')
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    
    def __init__(self):
        self.images: Dict[str, pygame.Surface] = {}
        self.sounds: Dict[str, pygame.mixer.Sound] = {}
        self.config: Dict[str, Any] = {}
        self._initialized = False
    
    def initialize(self) -> None:
        """初始化Pygame音频和字体模块"""
        if not self._initialized:
            pygame.mixer.init()
            pygame.font.init()
            self._initialized = True
    
    def load_image(self, filename: str) -> Optional[pygame.Surface]:
        """加载图片资源（仅支持.png格式）"""
        if not filename.endswith('.png'):
            print(f"错误：只支持.png格式图片: {filename}")
            return None
        
        if filename in self.images:
            return self.images[filename]
        
        filepath = os.path.join(self.IMAGES_DIR, filename)
        try:
            image = pygame.image.load(filepath).convert_alpha()
            self.images[filename] = image
            return image
        except pygame.error as e:
            print(f"加载图片失败 {filepath}: {e}")
            return None
    
    def load_sound(self, filename: str) -> Optional[pygame.mixer.Sound]:
        """加载音效资源（仅支持.wav格式）"""
        if not filename.endswith('.wav'):
            print(f"错误：只支持.wav格式音效: {filename}")
            return None
        
        if filename in self.sounds:
            return self.sounds[filename]
        
        filepath = os.path.join(self.SOUNDS_DIR, filename)
        
        # 如果文件不存在，静默返回None
        if not os.path.exists(filepath):
            return None
        
        try:
            sound = pygame.mixer.Sound(filepath)
            self.sounds[filename] = sound
            return sound
        except pygame.error as e:
            print(f"加载音效失败 {filepath}: {e}")
            return None
    
    def load_config(self, filename: str = 'default_config.yaml') -> Dict[str, Any]:
        """加载配置文件（仅支持.yaml格式）"""
        if not filename.endswith('.yaml'):
            print(f"错误：只支持.yaml格式配置文件: {filename}")
            return {}
        
        filepath = os.path.join(self.CONFIG_DIR, filename)
        try:
            content = FileManager.read_text_file(filepath)
            if content:
                config = ConfigParser.parse_yaml_simple(content)
                self.config = config
                return config
            return {}
        except Exception as e:
            print(f"加载配置文件失败 {filepath}: {e}")
            return {}
    
    def get_image(self, filename: str) -> Optional[pygame.Surface]:
        """获取已加载的图片"""
        return self.images.get(filename)
    
    def get_sound(self, filename: str) -> Optional[pygame.mixer.Sound]:
        """获取已加载的音效"""
        return self.sounds.get(filename)
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self.config.get(key, default)
    
    def create_default_resources(self) -> None:
        """创建默认资源（如果资源文件不存在）"""
        # 确保目录存在
        FileManager.ensure_dir(self.IMAGES_DIR)
        FileManager.ensure_dir(self.SOUNDS_DIR)
        FileManager.ensure_dir(self.CONFIG_DIR)
        FileManager.ensure_dir(self.DATA_DIR)
    
    def play_sound(self, filename: str) -> None:
        """播放音效"""
        sound = self.get_sound(filename)
        if sound:
            sound.play()
    
    def release_resources(self) -> None:
        """释放所有资源"""
        self.images.clear()
        self.sounds.clear()
        self.config.clear()


class ImageResource:
    """图片资源类"""
    
    # 图片文件名常量
    IMG_TANK_PLAYER1 = 'img_tank_player1.png'
    IMG_TANK_PLAYER2 = 'img_tank_player2.png'
    IMG_TANK_ENEMY = 'img_tank_enemy.png'
    IMG_BULLET = 'img_bullet.png'
    IMG_BRICK_WALL = 'img_brick_wall.png'
    IMG_STEEL_WALL = 'img_steel_wall.png'
    IMG_WATER = 'img_water.png'
    LEGACY_TANK = 'legacy_tank.png'
    
    def __init__(self, resource_manager: ResourceManager):
        self.rm = resource_manager
    
    def load_all_images(self) -> None:
        """加载所有图片资源"""
        image_files = [
            self.IMG_TANK_PLAYER1,
            self.IMG_TANK_PLAYER2,
            self.IMG_TANK_ENEMY,
            self.IMG_BULLET,
            self.IMG_BRICK_WALL,
            self.IMG_STEEL_WALL,
            self.IMG_WATER,
            self.LEGACY_TANK
        ]
        
        for filename in image_files:
            self.rm.load_image(filename)
    
    def get_player1_tank(self) -> Optional[pygame.Surface]:
        """获取玩家1坦克图片"""
        return self.rm.get_image(self.IMG_TANK_PLAYER1)
    
    def get_player2_tank(self) -> Optional[pygame.Surface]:
        """获取玩家2坦克图片"""
        return self.rm.get_image(self.IMG_TANK_PLAYER2)
    
    def get_enemy_tank(self) -> Optional[pygame.Surface]:
        """获取敌人坦克图片"""
        return self.rm.get_image(self.IMG_TANK_ENEMY)
    
    def get_bullet(self) -> Optional[pygame.Surface]:
        """获取子弹图片"""
        return self.rm.get_image(self.IMG_BULLET)
    
    def get_brick_wall(self) -> Optional[pygame.Surface]:
        """获取砖墙图片"""
        return self.rm.get_image(self.IMG_BRICK_WALL)
    
    def get_steel_wall(self) -> Optional[pygame.Surface]:
        """获取钢墙图片"""
        return self.rm.get_image(self.IMG_STEEL_WALL)
    
    def get_water(self) -> Optional[pygame.Surface]:
        """获取水域图片"""
        return self.rm.get_image(self.IMG_WATER)
    
    def get_legacy_tank(self) -> Optional[pygame.Surface]:
        """获取基础坦克素材"""
        return self.rm.get_image(self.LEGACY_TANK)


class SoundResource:
    """音效资源类"""
    
    # 音效文件名常量
    SOUND_SHOOT = 'sound_shoot.wav'
    SOUND_EXPLOSION = 'sound_explosion.wav'
    SOUND_HIT = 'sound_hit.wav'
    SOUND_GAME_START = 'sound_game_start.wav'
    SOUND_GAME_OVER = 'sound_game_over.wav'
    
    def __init__(self, resource_manager: ResourceManager):
        self.rm = resource_manager
    
    def load_all_sounds(self) -> None:
        """加载所有音效资源"""
        sound_files = [
            self.SOUND_SHOOT,
            self.SOUND_EXPLOSION,
            self.SOUND_HIT,
            self.SOUND_GAME_START,
            self.SOUND_GAME_OVER
        ]
        
        for filename in sound_files:
            self.rm.load_sound(filename)
    
    def play_shoot(self) -> None:
        """播放射击音效"""
        self.rm.play_sound(self.SOUND_SHOOT)
    
    def play_explosion(self) -> None:
        """播放爆炸音效"""
        self.rm.play_sound(self.SOUND_EXPLOSION)
    
    def play_hit(self) -> None:
        """播放击中音效"""
        self.rm.play_sound(self.SOUND_HIT)
    
    def play_game_start(self) -> None:
        """播放游戏开始音效"""
        self.rm.play_sound(self.SOUND_GAME_START)
    
    def play_game_over(self) -> None:
        """播放游戏结束音效"""
        self.rm.play_sound(self.SOUND_GAME_OVER)


class ConfigResource:
    """配置资源类"""
    
    DEFAULT_CONFIG = 'default_config.yaml'
    
    def __init__(self, resource_manager: ResourceManager):
        self.rm = resource_manager
    
    def load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return self.rm.load_config(self.DEFAULT_CONFIG)
    
    def get_tank_speed(self) -> int:
        """获取坦克速度"""
        return self.rm.get_config_value('tank_speed', 3)
    
    def get_bullet_speed(self) -> int:
        """获取子弹速度"""
        return self.rm.get_config_value('bullet_speed', 6)
    
    def get_bullet_cooldown(self) -> int:
        """获取子弹冷却时间（毫秒）"""
        return self.rm.get_config_value('bullet_cooldown', 500)
    
    def get_ai_difficulty(self) -> int:
        """获取AI难度（1-3）"""
        return self.rm.get_config_value('ai_difficulty', 1)
    
    def get_ai_tank_count(self) -> int:
        """获取AI坦克数量"""
        return self.rm.get_config_value('ai_tank_count', 3)
    
    def get_ai_move_interval(self) -> int:
        """获取AI移动间隔（毫秒）"""
        return self.rm.get_config_value('ai_move_interval', 1000)
    
    def get_ai_shoot_chance(self) -> float:
        """获取AI射击概率（0-1）"""
        return self.rm.get_config_value('ai_shoot_chance', 0.3)


# 全局资源管理器实例
_resource_manager: Optional[ResourceManager] = None


def get_resource_manager() -> ResourceManager:
    """获取全局资源管理器实例"""
    global _resource_manager
    if _resource_manager is None:
        _resource_manager = ResourceManager()
    return _resource_manager

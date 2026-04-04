"""
tank_main.py - 游戏主入口
初始化Pygame环境、调度各模块，处理游戏主循环（事件监听、画面刷新、逻辑更新）
"""

import sys
import pygame
from typing import Optional

from tank_utils import ScoreManager, CollisionDetector, GameTimer
from tank_resources import ResourceManager, ImageResource, SoundResource, ConfigResource, get_resource_manager
from tank_map import GameMap
from tank_player import PlayerTank, TankManager
from tank_ai import AIManager


class Game:
    """游戏主类"""
    
    # 游戏常量
    SCREEN_WIDTH = 832
    SCREEN_HEIGHT = 832
    FPS = 60
    
    # 游戏状态
    STATE_MENU = 0
    STATE_PLAYING = 1
    STATE_PAUSED = 2
    STATE_GAME_OVER = 3
    STATE_LEVEL_CLEAR = 4
    
    def __init__(self):
        pygame.init()
        
        # 创建窗口
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("坦克大战")
        self.clock = pygame.time.Clock()
        
        # 初始化资源管理器
        self.rm = get_resource_manager()
        self.rm.initialize()
        self.rm.create_default_resources()
        
        # 资源类
        self.image_resource = ImageResource(self.rm)
        self.sound_resource = SoundResource(self.rm)
        self.config_resource = ConfigResource(self.rm)
        
        # 加载配置
        self.config_resource.load_default_config()
        
        # 游戏模块
        self.game_map = GameMap(self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        self.tank_manager = TankManager()
        self.ai_manager = AIManager()
        self.score_manager = ScoreManager()
        self.game_timer = GameTimer()
        
        # 游戏状态
        self.game_state = self.STATE_MENU
        self.current_level = 1
        self.two_player_mode = False
        self.running = True
        
        # 字体
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        
        # 加载资源
        self._load_resources()
    
    def _load_resources(self) -> None:
        """加载游戏资源"""
        # 创建默认图片（如果文件不存在，使用程序生成的图形）
        self._create_default_images()
        
        # 尝试加载图片
        self.image_resource.load_all_images()
        self.sound_resource.load_all_sounds()
    
    def _create_default_images(self) -> None:
        """创建默认图片资源"""
        import os
        
        images_dir = self.rm.IMAGES_DIR
        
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
    
    def start_game(self, two_player: bool = False) -> None:
        """开始游戏"""
        self.two_player_mode = two_player
        self.current_level = 1
        self.score_manager.reset_score()
        self._init_level()
        self.game_state = self.STATE_PLAYING
        self.game_timer.start()
        self.sound_resource.play_game_start()
    
    def _init_level(self) -> None:
        """初始化关卡"""
        # 重置地图
        self.game_map.reset()
        
        # 重置坦克管理器
        self.tank_manager = TankManager()
        
        # 创建玩家1
        spawn1 = self.game_map.get_player1_spawn()
        player1 = PlayerTank(spawn1[0], spawn1[1], 1)
        self.tank_manager.add_player(player1)
        
        # 创建玩家2（如果是双人模式）
        if self.two_player_mode:
            spawn2 = self.game_map.get_player2_spawn()
            player2 = PlayerTank(spawn2[0], spawn2[1], 2)
            self.tank_manager.add_player(player2)
        
        # 初始化AI管理器
        self.ai_manager = AIManager()
        self.ai_manager.set_spawn_points(self.game_map.get_enemy_spawn_points())
        self.ai_manager.set_difficulty(min(self.current_level, 3))
        self.ai_manager.set_max_ai_count(3 + self.current_level // 2)
        self.ai_manager.spawn_initial_ai()
    
    def handle_events(self) -> None:
        """处理游戏事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_state == self.STATE_PLAYING:
                        self.game_state = self.STATE_PAUSED
                        self.game_timer.pause()
                    elif self.game_state == self.STATE_PAUSED:
                        self.game_state = self.STATE_PLAYING
                        self.game_timer.resume()
                
                elif event.key == pygame.K_r:
                    if self.game_state in [self.STATE_GAME_OVER, self.STATE_LEVEL_CLEAR]:
                        self.start_game(self.two_player_mode)
                
                elif event.key == pygame.K_1 and self.game_state == self.STATE_MENU:
                    self.start_game(two_player=False)
                
                elif event.key == pygame.K_2 and self.game_state == self.STATE_MENU:
                    self.start_game(two_player=True)
                
                elif event.key == pygame.K_q:
                    self.running = False
    
    def update(self) -> None:
        """更新游戏逻辑"""
        if self.game_state != self.STATE_PLAYING:
            return
        
        delta_time = self.clock.tick(self.FPS)
        
        # 获取按键状态
        keys = pygame.key.get_pressed()
        
        # 更新玩家
        for player in self.tank_manager.get_active_players():
            player.handle_input(keys, self.game_map)
        
        # 更新坦克管理器
        self.tank_manager.update_all(self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        
        # 更新AI
        players = self.tank_manager.get_active_players()
        self.ai_manager.update_all(delta_time, self.game_map, players, 
                                   self.SCREEN_WIDTH, self.SCREEN_HEIGHT)
        
        # 检查AI重生
        self.ai_manager.check_respawn(delta_time)
        
        # 检查子弹与障碍物碰撞
        self._check_bullet_obstacle_collisions()
        
        # 检查坦克与子弹碰撞
        self._check_tank_bullet_collisions()
        
        # 检查关卡完成
        if self.ai_manager.are_all_destroyed():
            self._level_clear()
        
        # 检查游戏结束
        if len(self.tank_manager.get_active_players()) == 0:
            self._game_over()
    
    def _check_bullet_obstacle_collisions(self) -> None:
        """检查子弹与障碍物的碰撞"""
        all_bullets = (self.tank_manager.get_all_bullets() + 
                      self.ai_manager.get_all_bullets())
        
        for bullet in all_bullets:
            if not bullet.is_active():
                continue
            
            obstacle = self.game_map.check_collision(bullet.get_rect())
            if obstacle:
                bullet.deactivate()
                
                if obstacle.is_destructible():
                    obstacle.destroy()
                    self.score_manager.destroy_brick()
                    self.sound_resource.play_hit()
                elif not obstacle.is_water():
                    self.sound_resource.play_hit()
    
    def _check_tank_bullet_collisions(self) -> None:
        """检查坦克与子弹的碰撞"""
        # 玩家子弹击中AI
        for player in self.tank_manager.get_active_players():
            for bullet in player.get_active_bullets():
                for ai in self.ai_manager.get_active_ai():
                    if bullet.get_rect().colliderect(ai.get_rect()):
                        bullet.deactivate()
                        ai.destroy()
                        player.add_score(100)
                        self.score_manager.destroy_enemy()
                        self.sound_resource.play_explosion()
                        break
        
        # AI子弹击中玩家
        for ai in self.ai_manager.get_active_ai():
            for bullet in ai.get_active_bullets():
                for player in self.tank_manager.get_active_players():
                    if bullet.get_rect().colliderect(player.get_rect()):
                        bullet.deactivate()
                        if not player.take_damage():
                            self.sound_resource.play_explosion()
                        break
    
    def _level_clear(self) -> None:
        """关卡完成"""
        self.current_level += 1
        self.score_manager.save_high_score()
        self._init_level()
    
    def _game_over(self) -> None:
        """游戏结束"""
        self.game_state = self.STATE_GAME_OVER
        self.score_manager.save_high_score()
        self.sound_resource.play_game_over()
    
    def draw(self) -> None:
        """绘制游戏画面"""
        # 清屏（黑色背景）
        self.screen.fill((0, 0, 0))
        
        if self.game_state == self.STATE_MENU:
            self._draw_menu()
        elif self.game_state == self.STATE_PLAYING:
            self._draw_game()
        elif self.game_state == self.STATE_PAUSED:
            self._draw_game()
            self._draw_pause_overlay()
        elif self.game_state == self.STATE_GAME_OVER:
            self._draw_game()
            self._draw_game_over()
        
        pygame.display.flip()
    
    def _draw_menu(self) -> None:
        """绘制菜单"""
        title = self.font_large.render("坦克大战", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.SCREEN_WIDTH // 2, 200))
        self.screen.blit(title, title_rect)
        
        option1 = self.font_medium.render("按 1 - 单人游戏", True, (0, 255, 0))
        option1_rect = option1.get_rect(center=(self.SCREEN_WIDTH // 2, 400))
        self.screen.blit(option1, option1_rect)
        
        option2 = self.font_medium.render("按 2 - 双人游戏", True, (255, 255, 0))
        option2_rect = option2.get_rect(center=(self.SCREEN_WIDTH // 2, 480))
        self.screen.blit(option2, option2_rect)
        
        quit_text = self.font_small.render("按 Q - 退出游戏", True, (200, 200, 200))
        quit_rect = quit_text.get_rect(center=(self.SCREEN_WIDTH // 2, 600))
        self.screen.blit(quit_text, quit_rect)
        
        # 显示最高分
        high_score_text = self.font_small.render(
            f"最高分: {self.score_manager.get_high_score()}", True, (255, 255, 0))
        high_score_rect = high_score_text.get_rect(center=(self.SCREEN_WIDTH // 2, 700))
        self.screen.blit(high_score_text, high_score_rect)
    
    def _draw_game(self) -> None:
        """绘制游戏画面"""
        # 绘制地图
        self.game_map.draw(
            self.screen,
            self.image_resource.get_brick_wall(),
            self.image_resource.get_steel_wall(),
            self.image_resource.get_water()
        )
        
        # 绘制坦克
        self.tank_manager.draw_all(
            self.screen,
            self.image_resource.get_player1_tank(),
            self.image_resource.get_player2_tank()
        )
        
        # 绘制AI
        self.ai_manager.draw_all(self.screen, self.image_resource.get_enemy_tank())
        
        # 绘制UI
        self._draw_ui()
    
    def _draw_ui(self) -> None:
        """绘制游戏UI"""
        # 关卡信息
        level_text = self.font_small.render(f"关卡: {self.current_level}", True, (255, 255, 255))
        self.screen.blit(level_text, (10, 10))
        
        # 得分
        score_text = self.font_small.render(f"得分: {self.score_manager.get_current_score()}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 50))
        
        # 剩余敌人
        enemy_count = len(self.ai_manager.get_active_ai())
        enemy_text = self.font_small.render(f"敌人: {enemy_count}", True, (255, 255, 255))
        self.screen.blit(enemy_text, (10, 90))
        
        # 玩家生命
        for i, player in enumerate(self.tank_manager.get_all_players()):
            lives_text = self.font_small.render(
                f"P{player.player_id} 生命: {player.get_lives()}", True, 
                (0, 255, 0) if player.player_id == 1 else (255, 255, 0))
            self.screen.blit(lives_text, (self.SCREEN_WIDTH - 200, 10 + i * 40))
    
    def _draw_pause_overlay(self) -> None:
        """绘制暂停遮罩"""
        overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font_large.render("游戏暂停", True, (255, 255, 255))
        pause_rect = pause_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
        hint_text = self.font_small.render("按 ESC 继续游戏", True, (200, 200, 200))
        hint_rect = hint_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_game_over(self) -> None:
        """绘制游戏结束画面"""
        overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("游戏结束", True, (255, 0, 0))
        game_over_rect = game_over_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        
        final_score_text = self.font_medium.render(
            f"最终得分: {self.score_manager.get_current_score()}", True, (255, 255, 255))
        final_score_rect = final_score_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(final_score_text, final_score_rect)
        
        high_score_text = self.font_medium.render(
            f"最高分: {self.score_manager.get_high_score()}", True, (255, 255, 0))
        high_score_rect = high_score_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(high_score_text, high_score_rect)
        
        restart_text = self.font_small.render("按 R 重新开始", True, (0, 255, 0))
        restart_rect = restart_text.get_rect(center=(self.SCREEN_WIDTH // 2, self.SCREEN_HEIGHT // 2 + 140))
        self.screen.blit(restart_text, restart_rect)
    
    def run(self) -> None:
        """运行游戏主循环"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.FPS)
        
        # 保存最高分
        self.score_manager.save_high_score()
        
        # 清理资源
        self.rm.release_resources()
        pygame.quit()
        sys.exit()


def main():
    """主函数"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()

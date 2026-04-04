import pygame
import sys
import time
from tank_utils import load_config, load_high_score, save_high_score, check_collision, calculate_score
from tank_map import GameMap
from tank_player import PlayerTank
from tank_ai import AITank
from tank_resources import get_resource_manager

class GameState:
    MENU = 0
    PLAYING = 1
    PAUSED = 2
    GAME_OVER = 3
    LEVEL_COMPLETE = 4

class TankGame:
    def __init__(self):
        pygame.init()
        self.config = load_config()
        self.screen_width = self.config['game']['screen_width']
        self.screen_height = self.config['game']['screen_height']
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption("坦克大战")
        self.clock = pygame.time.Clock()
        self.fps = self.config['game']['fps']
        self.font = pygame.font.Font(None, 36)
        
        self.state = GameState.MENU
        self.level = 1
        self.score = 0
        self.high_score = load_high_score()
        self.enemies_destroyed = 0
        self.two_players = False
        self.player1 = None
        self.player2 = None
        self.ai_tanks = []
        self.game_map = GameMap(self.screen_width, self.screen_height)
        self.resource_manager = get_resource_manager()

    def reset_game(self):
        self.level = 1
        self.score = 0
        self.enemies_destroyed = 0
        self.init_level()

    def init_level(self):
        self.game_map.generate_map()
        
        self.player1 = PlayerTank(80, self.screen_height - 100, 1, self.config)
        if self.two_players:
            self.player2 = PlayerTank(self.screen_width - 120, self.screen_height - 100, 2, self.config)
        
        self.spawn_ai_tanks()

    def spawn_ai_tanks(self):
        self.ai_tanks = []
        enemy_count = self.config['level']['base_enemy_count'] + (self.level - 1) * self.config['level']['enemy_count_increase']
        enemy_count = min(max(enemy_count, self.config['ai']['min_enemies']), self.config['ai']['max_enemies'])
        
        spawn_positions = [
            (80, 80),
            (self.screen_width // 2 - 20, 80),
            (self.screen_width - 120, 80)
        ]
        
        for i in range(enemy_count):
            pos = spawn_positions[i % len(spawn_positions)]
            ai_tank = AITank(pos[0], pos[1], self.config, self.level)
            self.ai_tanks.append(ai_tank)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_1:
                        self.two_players = False
                        self.reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_2:
                        self.two_players = True
                        self.reset_game()
                        self.state = GameState.PLAYING
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.PLAYING
                elif self.state == GameState.GAME_OVER or self.state == GameState.LEVEL_COMPLETE:
                    if event.key == pygame.K_r:
                        self.state = GameState.MENU

    def update(self):
        if self.state != GameState.PLAYING:
            return

        current_time = time.time() * 1000
        keys = pygame.key.get_pressed()
        
        self.player1.handle_input(keys)
        self.player1.update(self.game_map)
        
        if self.two_players and self.player2:
            self.player2.handle_input(keys)
            self.player2.update(self.game_map)
        
        for ai_tank in self.ai_tanks:
            ai_tank.update(self.game_map, current_time)
        
        self.check_collisions()
        
        if not self.player1.alive:
            if not self.two_players or (self.player2 and not self.player2.alive):
                self.state = GameState.GAME_OVER
                if self.score > self.high_score:
                    self.high_score = self.score
                    save_high_score(self.high_score)
        
        alive_ais = [ai for ai in self.ai_tanks if ai.alive]
        if len(alive_ais) == 0:
            self.state = GameState.LEVEL_COMPLETE

    def check_collisions(self):
        players = [self.player1]
        if self.two_players and self.player2:
            players.append(self.player2)
        
        for player in players:
            if not player.alive:
                continue
            
            for bullet in player.bullets:
                if not bullet.active:
                    continue
                
                for ai_tank in self.ai_tanks:
                    if ai_tank.alive and check_collision(bullet.rect, ai_tank.rect):
                        ai_tank.take_damage()
                        bullet.active = False
                        self.enemies_destroyed += 1
                        self.score = calculate_score(self.enemies_destroyed, self.game_map.bricks_destroyed, self.config)
        
        for ai_tank in self.ai_tanks:
            if not ai_tank.alive:
                continue
            
            for bullet in ai_tank.bullets:
                if not bullet.active:
                    continue
                
                for player in players:
                    if player.alive and check_collision(bullet.rect, player.rect):
                        player.take_damage()
                        bullet.active = False

    def render(self):
        self.screen.fill((0, 0, 0))
        
        if self.state == GameState.MENU:
            self.render_menu()
        elif self.state == GameState.PLAYING or self.state == GameState.PAUSED:
            self.render_game()
            if self.state == GameState.PAUSED:
                self.render_pause()
        elif self.state == GameState.GAME_OVER:
            self.render_game()
            self.render_game_over()
        elif self.state == GameState.LEVEL_COMPLETE:
            self.render_game()
            self.render_level_complete()
        
        pygame.display.flip()

    def render_menu(self):
        title = self.font.render("坦克大战", True, (255, 255, 255))
        option1 = self.font.render("1. 单人游戏", True, (255, 255, 255))
        option2 = self.font.render("2. 双人游戏", True, (255, 255, 255))
        high_score_text = self.font.render(f"最高分: {self.high_score}", True, (255, 215, 0))
        
        self.screen.blit(title, (self.screen_width // 2 - title.get_width() // 2, 150))
        self.screen.blit(option1, (self.screen_width // 2 - option1.get_width() // 2, 250))
        self.screen.blit(option2, (self.screen_width // 2 - option2.get_width() // 2, 300))
        self.screen.blit(high_score_text, (self.screen_width // 2 - high_score_text.get_width() // 2, 400))

    def render_game(self):
        self.game_map.render(self.screen)
        self.player1.render(self.screen)
        if self.two_players and self.player2:
            self.player2.render(self.screen)
        for ai_tank in self.ai_tanks:
            ai_tank.render(self.screen)
        
        score_text = self.font.render(f"得分: {self.score}", True, (255, 255, 255))
        level_text = self.font.render(f"关卡: {self.level}", True, (255, 255, 255))
        lives_text = self.font.render(f"生命: {self.player1.lives}", True, (255, 255, 255))
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(level_text, (self.screen_width - 120, 10))
        self.screen.blit(lives_text, (10, 50))

    def render_pause(self):
        pause_text = self.font.render("游戏暂停 - 按 P 继续", True, (255, 255, 0))
        self.screen.blit(pause_text, (self.screen_width // 2 - pause_text.get_width() // 2, self.screen_height // 2))

    def render_game_over(self):
        game_over_text = self.font.render("游戏结束 - 按 R 返回菜单", True, (255, 0, 0))
        self.screen.blit(game_over_text, (self.screen_width // 2 - game_over_text.get_width() // 2, self.screen_height // 2))

    def render_level_complete(self):
        level_complete_text = self.font.render(f"关卡 {self.level} 完成！按 R 返回菜单", True, (0, 255, 0))
        next_level_text = self.font.render("或等待3秒进入下一关", True, (255, 255, 255))
        self.screen.blit(level_complete_text, (self.screen_width // 2 - level_complete_text.get_width() // 2, self.screen_height // 2 - 30))
        self.screen.blit(next_level_text, (self.screen_width // 2 - next_level_text.get_width() // 2, self.screen_height // 2 + 30))
        
        pygame.display.flip()
        pygame.time.wait(3000)
        self.level += 1
        self.init_level()
        self.state = GameState.PLAYING

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(self.fps)

if __name__ == "__main__":
    game = TankGame()
    game.run()

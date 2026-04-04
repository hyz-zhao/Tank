import sys
import pygame
from tank_war.tank_resources import get_resource_manager
from tank_war.tank_utils import (
    GameState, GameMode, get_score_manager, 
    check_rect_collision, DIRECTION_UP
)
from tank_war.tank_map import GameMap
from tank_war.tank_player import PlayerTank
from tank_war.tank_ai import create_ai_tanks

class TankGame:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.resource_manager = get_resource_manager()
        self.config = self.resource_manager.load_config()
        self.screen_width = self.config['game']['screen_width']
        self.screen_height = self.config['game']['screen_height']
        self.fps = self.config['game']['fps']
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        pygame.display.set_caption(self.config['game']['title'])
        self.clock = pygame.time.Clock()
        self.score_manager = get_score_manager()
        self.state = GameState.MENU
        self.game_mode = GameMode.SINGLE
        self.difficulty = 'normal'
        self.level = 1
        self.max_level = self.config['level']['max_level']
        self.game_map = GameMap(self.screen_width, self.screen_height)
        self.players = []
        self.ai_tanks = []
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.running = True
    
    def reset_game(self):
        self.score_manager.reset_current_score()
        self.level = 1
        self._init_level()
    
    def _init_level(self):
        self.game_map.generate_map(self.level)
        self.players = []
        player1_config = self.config['tank']['player1']
        player1_color = tuple(self.config['colors']['player1'])
        spawn1 = self.game_map.get_player_spawn(1)
        player1 = PlayerTank(spawn1[0], spawn1[1], 1, player1_color, player1_config)
        self.players.append(player1)
        if self.game_mode == GameMode.COOP:
            player2_config = self.config['tank']['player2']
            player2_color = tuple(self.config['colors']['player2'])
            spawn2 = self.game_map.get_player_spawn(2)
            player2 = PlayerTank(spawn2[0], spawn2[1], 2, player2_color, player2_config)
            self.players.append(player2)
        self._spawn_enemies()
    
    def _spawn_enemies(self):
        ai_config = self.config['ai'][self.difficulty].copy()
        enemy_increment = self.config['level']['enemy_increment']
        speed_increment = self.config['level']['speed_increment']
        ai_config['count'] = min(ai_config['count'] + (self.level - 1) * enemy_increment, 8)
        ai_config['speed'] = ai_config['speed'] + (self.level - 1) * speed_increment
        spawn_positions = self.game_map.get_enemy_spawn_positions(ai_config['count'])
        enemy_color = tuple(self.config['colors']['enemy'])
        self.ai_tanks = create_ai_tanks(ai_config['count'], ai_config, spawn_positions, enemy_color)
    
    def _next_level(self):
        self.level += 1
        if self.level > self.max_level:
            self.state = GameState.VICTORY
        else:
            self._init_level()
            self.state = GameState.LEVEL_COMPLETE
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    self._handle_menu_input(event.key)
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_r:
                        self.reset_game()
                        self.state = GameState.PLAYING
                elif self.state in (GameState.GAME_OVER, GameState.VICTORY):
                    if event.key == pygame.K_r:
                        self.reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_m:
                        self.state = GameState.MENU
                elif self.state == GameState.LEVEL_COMPLETE:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
    
    def _handle_menu_input(self, key):
        if key == pygame.K_1:
            self.game_mode = GameMode.SINGLE
            self._select_difficulty()
        elif key == pygame.K_2:
            self.game_mode = GameMode.COOP
            self._select_difficulty()
    
    def _select_difficulty(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_e]:
            self.difficulty = 'easy'
        elif keys[pygame.K_h]:
            self.difficulty = 'hard'
        else:
            self.difficulty = 'normal'
        self.reset_game()
        self.state = GameState.PLAYING
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        current_time = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()
        all_tanks = self.players + self.ai_tanks
        for player in self.players:
            if player.active:
                player.handle_input(keys, self.game_map, all_tanks, current_time)
                player.update_bullets(self.screen_width, self.screen_height)
        for ai in self.ai_tanks:
            if ai.active:
                ai.update(self.game_map, all_tanks, current_time)
                ai.update_bullets(self.screen_width, self.screen_height)
        self._check_bullet_collisions()
        self._check_game_status()
    
    def _check_bullet_collisions(self):
        scoring_config = self.config['scoring']
        for player in self.players:
            for bullet in player.bullets[:]:
                if not bullet.active:
                    continue
                for ai in self.ai_tanks:
                    if ai.active and check_rect_collision(bullet.rect, ai.rect):
                        bullet.active = False
                        ai.take_damage()
                        self.score_manager.add_score(scoring_config['enemy_destroyed'])
                        break
                for obstacle in self.game_map.get_obstacles():
                    if check_rect_collision(bullet.rect, obstacle.rect):
                        bullet.active = False
                        if obstacle.can_be_destroyed():
                            self.game_map.destroy_obstacle(obstacle)
                            self.score_manager.add_score(scoring_config['brick_wall_destroyed'])
                        break
        for ai in self.ai_tanks:
            for bullet in ai.bullets[:]:
                if not bullet.active:
                    continue
                for player in self.players:
                    if player.active and check_rect_collision(bullet.rect, player.rect):
                        bullet.active = False
                        player.take_damage()
                        break
                for obstacle in self.game_map.get_obstacles():
                    if obstacle.is_solid() and check_rect_collision(bullet.rect, obstacle.rect):
                        bullet.active = False
                        if obstacle.can_be_destroyed():
                            self.game_map.destroy_obstacle(obstacle)
                        break
    
    def _check_game_status(self):
        all_players_dead = all(not p.active for p in self.players)
        if all_players_dead:
            self.state = GameState.GAME_OVER
            return
        all_enemies_dead = all(not ai.active for ai in self.ai_tanks)
        if all_enemies_dead:
            self._next_level()
    
    def draw(self):
        bg_color = tuple(self.config['colors']['background'])
        self.screen.fill(bg_color)
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.PLAYING:
            self._draw_game()
        elif self.state == GameState.PAUSED:
            self._draw_game()
            self._draw_pause()
        elif self.state == GameState.GAME_OVER:
            self._draw_game()
            self._draw_game_over()
        elif self.state == GameState.VICTORY:
            self._draw_game()
            self._draw_victory()
        elif self.state == GameState.LEVEL_COMPLETE:
            self._draw_game()
            self._draw_level_complete()
        pygame.display.flip()
    
    def _draw_menu(self):
        title = self.font.render("TANK WAR", True, (255, 255, 255))
        title_rect = title.get_rect(center=(self.screen_width // 2, 100))
        self.screen.blit(title, title_rect)
        menu_items = [
            "Press 1 - Single Player",
            "Press 2 - Two Players Co-op",
            "",
            "Difficulty: E (Easy) / N (Normal) / H (Hard)",
            "Hold difficulty key while pressing 1 or 2"
        ]
        for i, item in enumerate(menu_items):
            text = self.small_font.render(item, True, (200, 200, 200))
            text_rect = text.get_rect(center=(self.screen_width // 2, 200 + i * 40))
            self.screen.blit(text, text_rect)
        high_score_text = self.small_font.render(
            f"High Score: {self.score_manager.get_high_score()}", True, (255, 215, 0))
        high_rect = high_score_text.get_rect(center=(self.screen_width // 2, 450))
        self.screen.blit(high_score_text, high_rect)
    
    def _draw_game(self):
        self.game_map.draw(self.screen)
        for player in self.players:
            player.draw(self.screen)
        for ai in self.ai_tanks:
            ai.draw(self.screen)
        self._draw_hud()
    
    def _draw_hud(self):
        score_text = self.small_font.render(
            f"Score: {self.score_manager.get_current_score()}", True, (255, 255, 255))
        self.screen.blit(score_text, (10, 10))
        level_text = self.small_font.render(f"Level: {self.level}", True, (255, 255, 255))
        self.screen.blit(level_text, (10, 35))
        for i, player in enumerate(self.players):
            lives_text = self.small_font.render(
                f"P{i+1} Lives: {player.lives}", True, player.color)
            self.screen.blit(lives_text, (self.screen_width - 120, 10 + i * 25))
        enemy_count = sum(1 for ai in self.ai_tanks if ai.active)
        enemy_text = self.small_font.render(f"Enemies: {enemy_count}", True, (255, 100, 100))
        self.screen.blit(enemy_text, (10, 60))
    
    def _draw_pause(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        self.screen.blit(overlay, (0, 0))
        pause_text = self.font.render("PAUSED", True, (255, 255, 255))
        pause_rect = pause_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 30))
        self.screen.blit(pause_text, pause_rect)
        hint_text = self.small_font.render("ESC - Resume | R - Restart", True, (200, 200, 200))
        hint_rect = hint_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 20))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_game_over(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        game_over_text = self.font.render("GAME OVER", True, (255, 0, 0))
        game_over_rect = game_over_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        score_text = self.font.render(
            f"Final Score: {self.score_manager.get_current_score()}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        self.screen.blit(score_text, score_rect)
        hint_text = self.small_font.render("R - Restart | M - Menu", True, (200, 200, 200))
        hint_rect = hint_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 50))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_victory(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        victory_text = self.font.render("VICTORY!", True, (0, 255, 0))
        victory_rect = victory_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 50))
        self.screen.blit(victory_text, victory_rect)
        score_text = self.font.render(
            f"Final Score: {self.score_manager.get_current_score()}", True, (255, 255, 255))
        score_rect = score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
        self.screen.blit(score_text, score_rect)
        hint_text = self.small_font.render("R - Restart | M - Menu", True, (200, 200, 200))
        hint_rect = hint_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 50))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_level_complete(self):
        overlay = pygame.Surface((self.screen_width, self.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        level_text = self.font.render(f"LEVEL {self.level}", True, (255, 255, 0))
        level_rect = level_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 - 20))
        self.screen.blit(level_text, level_rect)
        hint_text = self.small_font.render("Press SPACE to continue", True, (200, 200, 200))
        hint_rect = hint_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 30))
        self.screen.blit(hint_text, hint_rect)
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
        self._cleanup()
    
    def _cleanup(self):
        self.resource_manager.cleanup()
        pygame.quit()
        sys.exit()


def main():
    game = TankGame()
    game.run()


if __name__ == '__main__':
    main()

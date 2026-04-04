import random
import pygame
from tank_resources import get_resource_manager

TILE_SIZE = 40
BRICK = 'brick'
STEEL = 'steel'
WATER = 'water'
BASE = 'base'

class Tile:
    def __init__(self, tile_type, x, y):
        self.tile_type = tile_type
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        self.destroyed = False
        self.impassable = tile_type in (STEEL, WATER)
        self.indestructible = tile_type in (STEEL, WATER, BASE)

    def can_pass(self):
        return not self.impassable

    def can_destroy(self):
        return not self.indestructible

class GameMap:
    def __init__(self, width, height):
        self.width = width // TILE_SIZE
        self.height = height // TILE_SIZE
        self.tiles = {}
        self.resource_manager = get_resource_manager()
        self.bricks_destroyed = 0

    def generate_map(self):
        self.tiles = {}
        self.bricks_destroyed = 0
        
        for x in range(self.width):
            self._add_tile(STEEL, x, 0)
            self._add_tile(STEEL, x, self.height - 1)
        for y in range(1, self.height - 1):
            self._add_tile(STEEL, 0, y)
            self._add_tile(STEEL, self.width - 1, y)
        
        self._add_tile(BASE, self.width // 2, self.height - 2)
        
        for x in range(self.width - 2):
            for y in range(self.height - 2):
                if x == 0 or y == 0:
                    continue
                if (x == 1 and y == self.height - 3) or (x == 2 and y == self.height - 3):
                    continue
                if random.random() < 0.15:
                    tile_type = random.choices([BRICK, STEEL, WATER], weights=[0.7, 0.15, 0.15])[0]
                    self._add_tile(tile_type, x, y)

    def _add_tile(self, tile_type, x, y):
        key = (x, y)
        self.tiles[key] = Tile(tile_type, x, y)

    def get_tile(self, x, y):
        return self.tiles.get((x, y))

    def check_collision(self, rect):
        for tile in self.tiles.values():
            if tile.destroyed:
                continue
            if rect.colliderect(tile.rect):
                return tile
        return None

    def destroy_tile(self, tile):
        if tile and tile.can_destroy() and not tile.destroyed:
            tile.destroyed = True
            if tile.tile_type == BRICK:
                self.bricks_destroyed += 1
            return True
        return False

    def render(self, surface):
        for tile in self.tiles.values():
            if tile.destroyed:
                continue
            
            image = self.resource_manager.load_image(tile.tile_type)
            if image:
                surface.blit(image, tile.rect.topleft)
            else:
                pygame.draw.rect(surface, (100, 100, 100), tile.rect)

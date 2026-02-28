import pygame, sys
from forest_classes import *
from forest_functions import *
from forest_player import *
import settings

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
        pygame.display.set_caption("forest game")
        self.clock = pygame.time.Clock()

        self.background, self.tile_grid = loadMap("map.txt")

        map_width = len(self.tile_grid[0]) * settings.TILE_SIZE
        map_height = len(self.tile_grid) * settings.TILE_SIZE
        self.camera = Camera(map_width, map_height, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)

        self.player = Player(x=2 * settings.TILE_SIZE, y=2 * settings.TILE_SIZE)

        self.objects = [
            Tree(4 * settings.TILE_SIZE, 5 * settings.TILE_SIZE),
            Tree(10 * settings.TILE_SIZE, 6 * settings.TILE_SIZE),
            Tree(17 * settings.TILE_SIZE, 4 * settings.TILE_SIZE),
        ]

        self.non_solid_objects = [
            ForegableObject(2 * settings.TILE_SIZE, 4 * settings.TILE_SIZE, "flower"),
            ForegableObject(8 * settings.TILE_SIZE, 10 * settings.TILE_SIZE, "flower"),
            ForegableObject(14 * settings.TILE_SIZE, 12 * settings.TILE_SIZE, "flower"),
        ]

        self.spawner = ObjectSpawner(self.tile_grid, self.objects, self.non_solid_objects)
        self.running = True

    def handleEvents(self):
        self.events = pygame.event.get()
        for event in self.events:
            if event.type == pygame.QUIT:
                self.running = False

    def update(self):
        self.player.handleInput(self.events, self.non_solid_objects, self.camera)
        self.player.move(self.tile_grid, self.objects)
        self.camera.update(self.player)
        self.spawner.update()

    def draw(self):
        self.screen.blit(self.background, (-self.camera.rect.x, -self.camera.rect.y))
        drawObjectsandEntities(self.screen, self.player, self.camera, self.objects, self.non_solid_objects)
        debug(settings.DEBUG, self.screen, self.camera, self.player, self.objects, self.non_solid_objects)
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handleEvents()
            self.update()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
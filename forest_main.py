import pygame, sys
from forest_classes import *
from forest_functions import *
import settings

TILE_SIZE = settings.TILE_SIZE
pygame.init()

screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
pygame.display.set_caption("forest game")

clock = pygame.time.Clock()
background, tile_grid = loadMap("map.txt")

map_width = len(tile_grid[0]) * TILE_SIZE
map_height = len(tile_grid) * TILE_SIZE
camera = Camera(map_width, map_height, settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT)

player = Player(x=2 * TILE_SIZE, y=2 * TILE_SIZE)

objects = [
    Tree(4 * TILE_SIZE, 5 * TILE_SIZE),
    Tree(10 * TILE_SIZE, 6 * TILE_SIZE),
    Tree(17 * TILE_SIZE, 4 * TILE_SIZE),
]

non_solid_objects = [
    ForegableObject(2 * TILE_SIZE, 4 * TILE_SIZE),
    ForegableObject(8 * TILE_SIZE, 10 * TILE_SIZE),
    ForegableObject(14 * TILE_SIZE, 12 * TILE_SIZE),
]

spawner = ObjectSpawner(tile_grid, objects, non_solid_objects)

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_e:
                player.inventory.open = not player.inventory.open

    screen.blit(background, (-camera.rect.x, -camera.rect.y))
    
    playerMove(player, tile_grid, objects)
    camera.update(player)
    
    spawner.update()
    
    # drawing entities and objects
    drawObjectsandEntities(screen, player, camera, objects, non_solid_objects)
            
    # debug
    debug(settings.DEBUG, screen, camera, player, objects, non_solid_objects)

    pygame.display.flip()   # update display
    clock.tick(60)

pygame.quit()
sys.exit()
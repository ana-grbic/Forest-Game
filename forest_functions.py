import pygame, json
from forest_classes import *
import settings

TILE_SIZE = settings.TILE_SIZE

def loadMap(map_file):
    with open("forest_tiles.json") as f:
        tile_defs = json.load(f)

    for tid, data in tile_defs.items():
        img = pygame.image.load(data["image"]).convert_alpha()
        img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE)) # resizing tiles (could be used for zooming in/out)
        data["surface"] = img

    with open(map_file) as f:
        map_rows = [line.strip().split() for line in f]

    map_ids = [[int(id_str) for id_str in row] for row in map_rows]

    # creating tiles
    tile_grid = []
    for y, row in enumerate(map_ids):
        tile_row = []
        for x, tid in enumerate(row):
            data = tile_defs[str(tid)]
            tile = Tile(tid, data["surface"], data["walkable"])
            tile_row.append(tile)
        tile_grid.append(tile_row)

    background = pygame.Surface((len(map_ids[0]) * TILE_SIZE, len(map_ids) * TILE_SIZE))
    for y, row in enumerate(tile_grid):
        for x, tile in enumerate(row):
            tile.draw(background, x * TILE_SIZE, y * TILE_SIZE)
            
    return background, tile_grid

def playerMove(player, tile_grid, objects):
    if not player.inventory.open:
        dx, dy = player.handleInput()
        if dx and dy:
            player.move(dx*0.7071, dy*0.7071, tile_grid, objects)
        else:
            player.move(dx, dy, tile_grid, objects)
        
def drawObjectsandEntities(screen, player, camera, objects, non_solid_objects):
    for obj in non_solid_objects:
        obj.draw(screen, camera)
        
    for obj in objects:
        if player.collision_rect.bottom >= obj.collision_rect.top:
            obj.draw(screen, camera)
            
    screen.blit(player.image, camera.apply(player.rect))
    
    for obj in objects:
        if player.collision_rect.bottom <= obj.collision_rect.top:
            obj.draw(screen, camera) 
            
    player.inventory.draw(screen)

def drawCollisionBox(screen, camera, obj, color=(255, 0, 0), width=2):
    # debugging function to draw collision boxes
    if not hasattr(obj, "collision_rect"):
        return

    pygame.draw.rect(
        screen,
        color,
        (
            obj.collision_rect.x - camera.rect.x,
            obj.collision_rect.y - camera.rect.y,
            obj.collision_rect.width,
            obj.collision_rect.height,
        ),
        width,
    )

def drawBox(screen, camera, obj, color=(0, 0, 255), width=2):
    # debugging function to draw a box around an object's area
    pygame.draw.rect(
        screen,
        color,
        (
            obj.area_rect.x - camera.rect.x,
            obj.area_rect.y - camera.rect.y,
            obj.area_rect.width,
            obj.area_rect.height,
        ),
        width,
    )

def debug(debug, screen, camera, player, objects, non_solid_objects):
    if debug:
        drawCollisionBox(screen, camera, player)
        for obj in objects:
            drawCollisionBox(screen, camera, obj)
        for obj in non_solid_objects:
            drawBox(screen, camera, obj)
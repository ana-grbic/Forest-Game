import os
import pygame
import settings
import math
from forest_classes import Inventory
TILE_SIZE = settings.TILE_SIZE

class Player:
    def __init__(self, x, y, speed=0.03 * TILE_SIZE):
        image_path = os.path.join("assets", "player.png")
        self.image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (TILE_SIZE, TILE_SIZE))
        
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = speed
        
        # step accumulators
        self.dx_acc = 0.0
        self.dy_acc = 0.0
        
        self.inventory = Inventory()
        
        self.collision_rect = pygame.Rect(
            self.rect.x + 24 * TILE_SIZE // 64,
            self.rect.bottom - 8 * TILE_SIZE // 64,
            14 * TILE_SIZE // 64,
            8 * TILE_SIZE // 64
        )
    
    def handleInput(self, events, non_solid_objects, camera):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    self.inventory.open = not self.inventory.open
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_pos = pygame.mouse.get_pos()
                    self.pickUpItem(mouse_pos, non_solid_objects, camera)
                    
    def pickUpItem(self, mouse_pos, non_solid_objects, camera):
        world_mouse_pos = (mouse_pos[0] + camera.rect.x, mouse_pos[1] + camera.rect.y)
    
        for obj in non_solid_objects:
            if obj.rect.collidepoint(world_mouse_pos):
                distance = math.sqrt((self.rect.centerx - obj.rect.centerx) ** 2 + (self.rect.centery - obj.rect.centery) ** 2)
                if distance <= 100:
                    self.inventory.addItem(obj.name, obj.image)
                    non_solid_objects.remove(obj)
                break

    def move(self, tile_grid, objects):
        def handleMovementInput():
            keys = pygame.key.get_pressed()
            dx, dy = 0, 0
            if keys[pygame.K_a]:
                dx = -self.speed
            if keys[pygame.K_d]:
                dx = self.speed
            if keys[pygame.K_w]:
                dy = -self.speed
            if keys[pygame.K_s]:
                dy = self.speed
            return dx, dy
        
        def canMoveInDirection(rect):
            tile_size = tile_grid[0][0].image.get_width()
            left_tile = rect.left // tile_size
            right_tile = rect.right // tile_size
            top_tile = rect.top // tile_size
            bottom_tile = rect.bottom // tile_size

            # clamp tile indices to grid bounds
            max_y = len(tile_grid) - 1
            max_x = len(tile_grid[0]) - 1
            left_tile = max(0, min(left_tile, max_x))
            right_tile = max(0, min(right_tile, max_x))
            top_tile = max(0, min(top_tile, max_y))
            bottom_tile = max(0, min(bottom_tile, max_y))

            # check collision for tiles
            for y in range(top_tile, bottom_tile + 1):
                for x in range(left_tile, right_tile + 1):
                    if not tile_grid[y][x].walkable:
                        return False
                    
            # check collision for objects
            for obj in objects:
                if hasattr(obj, "collision_rect") and rect.colliderect(obj.collision_rect):
                    return False

            return True
        
        if not self.inventory.open:
            dx, dy = handleMovementInput()
            if dx and dy:
                dx *= 0.7071
                dy *= 0.7071
            
            # update accumulators with new input
            self.dx_acc += dx
            self.dy_acc += dy

            # diagonal movement
            while abs(self.dx_acc) >= 1 and abs(self.dy_acc) >= 1:
                step_x = 1 if self.dx_acc > 0 else -1
                step_y = 1 if self.dy_acc > 0 else -1

                new_rect = self.collision_rect.move(step_x, step_y)
                if canMoveInDirection(new_rect):
                    self.rect.x += step_x
                    self.rect.y += step_y
                    self.collision_rect.x += step_x
                    self.collision_rect.y += step_y
                else:
                    if canMoveInDirection(self.collision_rect.move(step_x, 0)):
                        self.rect.x += step_x
                        self.collision_rect.x += step_x
                    elif canMoveInDirection(self.collision_rect.move(0, step_y)):
                        self.rect.y += step_y
                        self.collision_rect.y += step_y
                self.dx_acc -= step_x
                self.dy_acc -= step_y

            # horizontal movement only
            while abs(self.dx_acc) >= 1 and abs(self.dy_acc) < 1:
                step_x = 1 if self.dx_acc > 0 else -1
                if canMoveInDirection(self.collision_rect.move(step_x, 0)):
                    self.rect.x += step_x
                    self.collision_rect.x += step_x
                self.dx_acc -= step_x

            # vertical movement only
            while abs(self.dy_acc) >= 1 and abs(self.dx_acc) < 1:
                step_y = 1 if self.dy_acc > 0 else -1
                if canMoveInDirection(self.collision_rect.move(0, step_y)):
                    self.rect.y += step_y
                    self.collision_rect.y += step_y
                self.dy_acc -= step_y

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)
import os
import pygame
import settings
import random

TILE_SIZE = settings.TILE_SIZE

class Tile:
    def __init__(self, tile_id, image, walkable=False):
        self.id = tile_id
        self.image = image
        self.walkable = walkable
        
    def draw(self, surface, x, y):
            surface.blit(self.image, (x, y))
            
class Camera:
    def __init__(self, map_width, map_height, screen_width, screen_height):
        self.rect = pygame.Rect(0, 0, map_width, map_height)
        self.screen_width = screen_width
        self.screen_height = screen_height

    def apply(self, rect):
        # apply camera offset to object
        return rect.move(-self.rect.x, -self.rect.y)

    def update(self, target):
        # center the camera on the player
        self.rect.x = target.rect.centerx - self.screen_width // 2
        self.rect.y = target.rect.centery - self.screen_height // 2

        # clamp to map boundaries
        self.rect.x = max(0, min(self.rect.x, self.rect.width - self.screen_width))
        self.rect.y = max(0, min(self.rect.y, self.rect.height - self.screen_height))
            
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

    def handleInput(self):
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

    def move(self, dx, dy, tile_grid, objects):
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
        
class Inventory:
    def __init__(self, x = (settings.SCREEN_WIDTH - (640 * TILE_SIZE // TILE_SIZE)) // 2, y = (settings.SCREEN_HEIGHT - (384 * TILE_SIZE // TILE_SIZE)) // 2):
        image_path = os.path.join("assets", "inventory.png")
        self.image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (640 * TILE_SIZE // TILE_SIZE, 384 * TILE_SIZE // TILE_SIZE))
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.open = False
        self.items = {}
        
    def addItem(self, item_name, quantity=1):
        if item_name in self.items:
            self.items[item_name] += quantity
        else:
            self.items[item_name] = quantity
            
    def removeItem(self, item_name, quantity=1):
        if item_name in self.items:
            self.items[item_name] -= quantity
            if self.items[item_name] <= 0:
                del self.items[item_name]
                
    def hasItem(self, item_name, quantity=1):
        return self.items.get(item_name, 0) >= quantity
    
    def draw(self, surface):
        if self.open:
            surface.blit(self.image, self.rect.topleft)
        
class Object:
    def __init__(self, x, y, image):
        self.image = image
        self.rect = image.get_rect(topleft=(x, y))

    def draw(self, screen, camera):
        screen.blit(self.image, (self.rect.x - camera.rect.x, self.rect.y - camera.rect.y))
        
class Tree(Object):
    def __init__(self, x, y):
        image_path = os.path.join("assets", "tree.png")
        image = pygame.image.load(image_path).convert_alpha()
        image = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE * 2))

        super().__init__(x, y, image)

        self.collision_rect = pygame.Rect(
            self.rect.x + 24 * TILE_SIZE // 64,
            self.rect.bottom - 15 * TILE_SIZE // 64,
            14 * TILE_SIZE // 64,
            15 * TILE_SIZE // 64
        )
        
class ForegableObject(Object):
    def __init__(self, x, y):
        image_path = os.path.join("assets", "rainbow_flowers.png")
        image = pygame.image.load(image_path).convert_alpha()
        image = pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))

        super().__init__(x, y, image)
        
        self.area_rect = pygame.Rect(
            self.rect.x + 12 * TILE_SIZE // 64,
            self.rect.bottom - 55 * TILE_SIZE // 64,
            35 * TILE_SIZE // 64,
            35 * TILE_SIZE // 64
        )
        
class ObjectSpawner:
    def __init__(self, tile_grid, solid_objects, non_solid_objects,
                 spawn_interval=5000, max_objects=None):
        
        self.tile_grid = tile_grid
        self.solid_objects = solid_objects
        self.non_solid_objects = non_solid_objects
        self.spawn_interval = spawn_interval
        self.max_objects = max_objects
        self.last_spawn = 0

    def is_area_free(self, x, y, width, height):
        start_tile_x = x // TILE_SIZE
        start_tile_y = y // TILE_SIZE
        end_tile_x = (x + width - 1) // TILE_SIZE
        end_tile_y = (y + height - 1) // TILE_SIZE

        for tx in range(start_tile_x, end_tile_x + 1):
            for ty in range(start_tile_y, end_tile_y + 1):
                if not self.tile_grid[tx][ty].walkable:
                    return False

        new_rect = pygame.Rect(x, y, width, height)

        for obj in self.solid_objects:
            if hasattr(obj, "collision_rect") and obj.collision_rect:
                if new_rect.colliderect(obj.collision_rect):
                    return False

        for obj in self.non_solid_objects:
            if hasattr(obj, "area_rect") and obj.area_rect.colliderect(new_rect):
                return False

        return True

    def update(self):
        # needs to not be checked every frame, change later
        now = pygame.time.get_ticks()
        if now - self.last_spawn < self.spawn_interval:
            return

        if self.max_objects is not None and len(self.non_solid_objects) >= self.max_objects:
            return

        self.last_spawn = now
        max_attempts = 50

        for _ in range(max_attempts):
            x = random.randint(0, len(self.tile_grid) * TILE_SIZE - TILE_SIZE)
            y = random.randint(0, len(self.tile_grid[0]) * TILE_SIZE - TILE_SIZE)

            if self.is_area_free(x, y, TILE_SIZE, TILE_SIZE):
                new_object = ForegableObject(x, y)
                self.non_solid_objects.append(new_object)
                break
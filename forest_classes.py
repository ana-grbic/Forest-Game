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
        
class Inventory:
    def __init__(self, x = (settings.SCREEN_WIDTH - (640 * TILE_SIZE // TILE_SIZE)) // 2, y = (settings.SCREEN_HEIGHT - (384 * TILE_SIZE // TILE_SIZE)) // 2):
        image_path = os.path.join("assets", "inventory.png")
        self.image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (640 * TILE_SIZE // TILE_SIZE, 384 * TILE_SIZE // TILE_SIZE))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.font = pygame.font.SysFont(None, 20)
        
        self.open = False
        self.items = {}
        
    def addItem(self, item_name, image):
        if item_name in self.items:
            self.items[item_name].quantity += 1
        else:
            self.items[item_name] = Item(item_name, image, 1)
            
    def removeItem(self, item_name, quantity):
        if item_name in self.items:
            self.items[item_name].quantity -= quantity
            if self.items[item_name].quantity <= 0:
                del self.items[item_name]
                
    def hasItem(self, item_name, quantity):
        return self.items.get(item_name) is not None and self.items[item_name].quantity >= quantity
    
    def draw(self, surface):
        if self.open:
            surface.blit(self.image, self.rect.topleft)
            
            cols = 7
            rows = 4
            slot_size = TILE_SIZE // 2
            start_x = self.rect.x + (2.5 * slot_size)
            start_y = self.rect.y + (1.5 * slot_size)

            for i, item in enumerate(self.items.values()):
                if i >= cols * rows:
                    break
                col = i % cols
                row = i // cols
                slot_x = start_x + col * slot_size
                slot_y = int(start_y + row * slot_size)
                
                image = pygame.transform.scale(item.image, (TILE_SIZE // 2, TILE_SIZE // 2))
                surface.blit(image, (slot_x, slot_y))
                
                qty_text = self.font.render(str(item.quantity), True, (255, 255, 255))
                surface.blit(qty_text, (slot_x + slot_size - qty_text.get_width(), slot_y + slot_size - qty_text.get_height()))
            
class Item:
    def __init__(self, name, image, quantity):
        self.name = name
        self.image = image
        self.quantity = quantity
        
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
    def __init__(self, x, y, name):
        self.name = name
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
                new_object = ForegableObject(x, y, "flower")
                self.non_solid_objects.append(new_object)
                break
import pygame
from settings import *

class Player:
    def __init__(self):
        # Создаем игрока на основе PLAYER_X, PLAYER_Y
        self.rect = pygame.Rect(PLAYER_X, PLAYER_Y, TILE_SIZE, TILE_SIZE)
        self.speed = SPEED

        # ЗАГРУЗКА СПРАЙТА
        # Загружаем все направления в словарь
        self.sprites = {
            "down": pygame.image.load("sprites/player_down.png").convert_alpha(),
            "up": pygame.image.load("sprites/player_up.png").convert_alpha(),
            "left": pygame.image.load("sprites/player_left.png").convert_alpha(),
            "right": pygame.image.load("sprites/player_right.png").convert_alpha()
        }

        # Масштабируем их все сразу
        for key in self.sprites:
            self.sprites[key] = pygame.transform.scale(self.sprites[key], (TILE_SIZE * 1.5, TILE_SIZE * 1.5))

        # Текущий спрайт (по умолчанию смотрим вниз)
        self.current_direction = "down"

    def handle_movement(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0

        # Перемещение кролика по ферме
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: 
            dx = -1
            self.current_direction = "left"
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: 
            dx = 1
            self.current_direction = "right"
        if keys[pygame.K_UP] or keys[pygame.K_w]: 
            dy = -1
            self.current_direction = "up"
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: 
            dy = 1
            self.current_direction = "down"

        # Если мы куда-то движемся
        if dx != 0 or dy != 0:
            # Если идем по диагонали, корректируем скорость
            if dx != 0 and dy != 0:
                # 0.7071 — это 1 деленная на корень из 2. 
                # Это "срезает" лишнюю скорость диагонали.
                actual_speed = self.speed * 0.7071
            else:
                actual_speed = self.speed
            
            self.rect.x += dx * actual_speed
            self.rect.y += dy * actual_speed

        # Границы экрана (WIDTH и HEIGHT из settings.py)
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > WIDTH: self.rect.right = WIDTH
        if self.rect.top < 0: self.rect.top = 0
        if self.rect.bottom > HEIGHT: self.rect.bottom = HEIGHT


    def draw(self, screen):
        image_to_draw = self.sprites[self.current_direction]
        screen.blit(image_to_draw, (self.rect.x, self.rect.y))
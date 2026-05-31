import pygame

#шрифты
pygame.font.init()
MY_FONT = pygame.font.SysFont('Arial', 24)
UI_FONT = pygame.font.SysFont('Arial', 18)
INV_FONT = pygame.font.SysFont('Arial', 12)

#экран
WIDTH = 1280
HEIGHT = 720
FPS = 60
TILE_SIZE = 64

#игрок (возможно уберется скоро)
SPEED = 7
PLAYER_X = WIDTH // 2 - 32
PLAYER_Y = HEIGHT // 2 - 32

# Настройки финального трофея (цель игры)
GOLDEN_CARROT_PRICE = 300


#основные цвета
GROUND_COLOR = (70, 45, 20)
WHITE = (255, 255, 255)
UI_BG_COLOR = (30, 30, 30, 150)

# Цвета для интерфейса
WHITE = (245, 245, 245)
PINK = (255, 185, 195)     # Клубника / Верстак крафта
BLUE = (175, 215, 235)     # Черника / Столик магазина
PURPLE = (215, 200, 235)   # Кровать / Сохранение
GREEN = (185, 235, 195)    # Мята / Отображение баланса
DARK_BG = (45, 45, 55)            # Мягкий темный фон для меню
WIN_GOLD = (255, 215, 0)          # Красивый золотой цвет для победы


# Экономика: Цены покупки семян и продажи готовых напитков
SEED_PRICES = {
    'strawberry_seed': 15,
    'blueberry_seed': 25,
    'mint_seed': 10
}

DRINK_PRICES = {
    'strawberry_mojito': 120,
    'blueberry_fresh': 150,
    'mint_tonic': 70
}

# Стоимость покупки новой грядки
BED_UNLOCK_PRICE = 150

# Размер трофея (3x3 тайла)
TROPHY_SIZE = TILE_SIZE * 2
# Позиция трофея (центр экрана, но сдвинут вверх на -120 пикселей)
TROPHY_X = WIDTH // 2 - (TROPHY_SIZE // 2) 
TROPHY_Y = HEIGHT // 2 - (TROPHY_SIZE // 2) - 140

# Прямоугольник для удобства
TROPHY_RECT = pygame.Rect(TROPHY_X, TROPHY_Y, TROPHY_SIZE, TROPHY_SIZE)

# Рецепты крафта
RECIPES = [
    {'id': 'strawberry_mojito', 'name': 'Клубничный Мохито', 'ingredients': {'strawberry': 2, 'mint': 1}},
    {'id': 'blueberry_fresh', 'name': 'Черничный Фреш', 'ingredients': {'blueberry': 2, 'mint': 1}},
    {'id': 'mint_tonic', 'name': 'Мятный Тоник', 'ingredients': {'mint': 3}}
]

PLANTS_DATA = {
    'strawberry': {
        'name': 'Клубника',
        'growth_speed': 7000,        # 7000 мс = 7 секунд на одну стадию роста
        'color': (150, 0, 0),
        'sprite_prefix': 'strawberry'
    },
    'blueberry': {
        'name': 'Голубика',
        'growth_speed': 7000,       # 10000 мс = 10 секунд на одну стадию
        'color': (0, 0, 150),
        'sprite_prefix': 'blueberry'
    },
    'mint': {
        'name': 'Мята',
        'growth_speed': 4000,        # 4000 мс = 4 секунды на одну стадию
        'color': (0, 150, 0),
        'sprite_prefix': 'mint'
    }
}

ITEM_NAMES = {
    'strawberry_seed': 'Семена Клубники',
    'blueberry_seed': 'Семена Голубики',
    'mint_seed': 'Семена Мяты',
    'strawberry': 'Клубника',
    'blueberry': 'Голубика',
    'mint': 'Мята',
    'strawberry_mojito': 'Клубничный Мохито',
    'blueberry_fresh': 'Черничный Фреш',
    'mint_tonic': 'Мятный Тоник',
    'golden_trofei': 'Золотая Морковка'
}
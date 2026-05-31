import pygame
import os

class AssetManager:
    def __init__(self):
        # главный словарь, который требуют другие модули игры
        self.images = {}
        
        # отдельные словари для удобной сортировки в инвентаре и на грядках
        self.seeds = {}
        self.crops = {}
        self.drinks = {}
        
        self.load_assets()

    def load_assets(self):
        folder = "sprites"

        # 1. Регистрируем напитки
        drinks_files = {
            'strawberry_mojito': "Strawberry Mojito.png",
            'blueberry_fresh': "Blueberry Fresh.png",
            'mint_tonic': "Mint Tonic.png"
        }

        for item_key, file_name in drinks_files.items():
            path = os.path.join(folder, file_name)
            try:
                img = pygame.image.load(path).convert_alpha()
                # Сжимаем картинку до 48х48
                img = pygame.transform.scale(img, (48, 48))
                
                self.images[item_key] = img
                self.drinks[item_key] = img
                print(f"ассет напитка [{item_key}] успешно загружен и сжат до 48х48!")
            except pygame.error as e:
                # если файл не найден — выведется точная причина в консоль
                print(f"ошибка: не удалось загрузить файл напитка {file_name}. Проверь имя! Системная ошибка: {e}")

        # 2. Регистрируем семена
        game_items = {
            'seeds': {
                'strawberry_seed': 'seed_strawberry.png',
                'blueberry_seed': 'seed_blueberry.png',
                'mint_seed': 'seed_mint.png'
            },
            'crops': {
                'strawberry': 'item_strawberry.png',
                'blueberry': 'item_blueberry.png',
                'mint': 'item_mint.png'
            }
        }

        # загружаем семена
        for item_key, file_name in game_items['seeds'].items():
            path = os.path.join(folder, file_name)
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (48, 48))
                self.images[item_key] = img
                self.seeds[item_key] = img
            except pygame.error:
                pass

        # загружаем чистый урожай
        for item_key, file_name in game_items['crops'].items():
            path = os.path.join(folder, file_name)
            try:
                img = pygame.image.load(path).convert_alpha()
                img = pygame.transform.scale(img, (48, 48))
                self.images[item_key] = img
                self.crops[item_key] = img
            except pygame.error:
                pass
        
        # загружаем спрайт золотой морковки
        try:
            path = os.path.join("sprites", "golden_trofei.png")
            img = pygame.image.load(path).convert_alpha()
            img = pygame.transform.scale(img, (48, 48))
            self.images['golden_trofei'] = img
        except pygame.error:
            print("Внимание: Спрайт золотой морковки не найден!")

        # если файлы не нашлись — создаем цветные квадраты-подстраховки
        self.create_fallback_sprites()

    def create_fallback_sprites(self):
        # красивые мягкие цвета на случай, если png не прочитался
        fallback_colors = {
            'strawberry_mojito': (225, 50, 80),
            'blueberry_fresh': (75, 65, 155),
            'mint_tonic': (60, 185, 115)
        }
        for item_key, color in fallback_colors.items():
            if item_key not in self.images:
                surface = pygame.Surface((48, 48))
                surface.fill(color)
                # заполняем заглушками абсолютно все структуры
                self.images[item_key] = surface
                self.drinks[item_key] = surface
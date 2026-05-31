import pygame
from settings import *

class Inventory:
    def __init__(self, slots_count=9):
        self.slots_count = slots_count  # Количество ячеек в хотбаре (по умолчанию 9)
        
        # Инициализируем пустые слоты. Каждый слот — это словарь с техническим именем, количеством и типом предмета
        self.slots = [{'item': None, 'count': 0, 'type': None} for _ in range(slots_count)]
        self.active_slot = 0            # Индекс выбранного в данный момент слота (от 0 до 8)
        self.money = 100                # Стартовый капитал игрока
        self.has_golden_carrot = False  # Главный флаг трофея — куплена ли финальная золотая морковка (цель игры)
        
        self.icon_size = (48, 48)       # Стандартный размер иконок предметов для отображения в интерфейсе

        # === АВТОМАТИЧЕСКАЯ ЗАГРУЗКА ВСЕХ СПРАЙТОВ ПРЕДМЕТОВ ===
        self.icons = {}                 # Локальный словарь для хранения загруженных картинок

        # Перечень путей ко всем графическим ресурсам инвентаря
        items_to_load = {
            'strawberry': 'sprites/item_strawberry.png',
            'blueberry': 'sprites/item_blueberry.png',
            'mint': 'sprites/item_mint.png',
            'strawberry_seed': 'sprites/seed_strawberry.png',
            'blueberry_seed': 'sprites/seed_blueberry.png',
            'mint_seed': 'sprites/seed_mint.png',
            'strawberry_mojito': 'sprites/Strawberry Mojito.png',
            'blueberry_fresh': 'sprites/Blueberry Fresh.png',
            'mint_tonic': 'sprites/Mint Tonic.png',
            'golden_trofei': 'sprites/golden_trofei.png'
        }

        # Выдаем игроку 3 семечки мяты в самый первый слот (индекс 0) на старте игры, чтобы было с чего начать ферму
        self.slots[0] = {
            'item': 'mint_seed', 
            'type': 'seed', 
            'count': 3
        }
        
        # Циклом загружаем картинки из списка
        for item_key, file_path in items_to_load.items():
            try:
                # Пытаемся загрузить изображение с поддержкой прозрачности (.convert_alpha)
                raw_img = pygame.image.load(file_path).convert_alpha()
                # Сразу масштабируем картинку под размер ячейки инвентаря (48x48 пикселей)
                self.icons[item_key] = pygame.transform.scale(raw_img, self.icon_size)
                print(f"Спрайт для [{item_key}] успешно загружен в инвентарь!")
            except FileNotFoundError:
                # Если файла по указанному пути нет, игра не вылетает, а создает текстовую заглушку
                print(f"Предупреждение: Файл {file_path} не найден. Для него будет использован текст.")
                self.icons[item_key] = None

    def add_item(self, item_name, item_type, amount=1):
        # Первый проход цикла: ищем, есть ли уже такой предмет в инвентаре, чтобы сгруппировать их
        for slot in self.slots:
            if slot['item'] == item_name:
                slot['count'] += amount
                return True # Предмет успешно добавлен в существующий стак
                
        # Второй проход цикла: если стака нет, ищем самую первую свободную ячейку
        for slot in self.slots:
            if slot['item'] is None:
                slot['item'] = item_name
                slot['count'] = amount
                slot['type'] = item_type
                return True # Предмет занял новую ячейку
                
        return False # Инвентарь полностью забит, добавить предмет не получилось

    def consume_active_item(self):
        # Метод траты предмета из активной руки кролика (например, при посадке семян на грядку)
        slot = self.slots[self.active_slot]
        if slot['item'] and slot['count'] > 0:
            slot['count'] -= 1         # Уменьшаем количество на единицу
            item = slot['item']        # Запоминаем имя потраченного предмета для возврата
            
            # Если ресурсы в слоте закончились, полностью очищаем ячейку
            if slot['count'] == 0:
                slot['item'] = None
                slot['type'] = None
            return item                # Возвращаем имя предмета, чтобы грядка знала, что на неё посадили
        return None

    def get_item_count(self, item_name):
        # Быстрый подсчет общего количества конкретного ресурса в инвентаре
        for slot in self.slots:
            if slot['item'] == item_name:
                return slot['count']
        return 0

    def remove_item(self, item_name, amount):
        # Принудительное удаление нужного количества предметов (например, при продаже)
        for slot in self.slots:
            if slot['item'] == item_name:
                if slot['count'] >= amount:
                    slot['count'] -= amount
                    # Если стак опустел, зануляем слот
                    if slot['count'] == 0:
                        slot['item'] = None
                        slot['type'] = None
                    return True
        return False # Если нужного количества предметов не нашлось

    def draw(self, screen, assets=None):
        box_size = 60                       # Размер одного квадратного слота на экране
        spacing = 10                        # Расстояние между ячейками хотбара
        # Считаем общую ширину всего хотбара, чтобы ровно его центрировать
        total_width = (box_size + spacing) * self.slots_count - spacing
        start_x = (WIDTH - total_width) // 2
        start_y = HEIGHT - box_size - 20    # Прижимаем инвентарь к нижней части экрана с отступом 20px

        # --- ОТРИСОВКА НАЗВАНИЯ ВЫБРАННОГО ПРЕДМЕТА НАД ИНВЕНТАРЕМ ---
        active_slot_data = self.slots[self.active_slot]
        if active_slot_data['item']:
            # Переводим техническое имя в красивое русское с помощью словаря ITEM_NAMES из settings.py
            full_name = ITEM_NAMES.get(active_slot_data['item'], active_slot_data['item'])
            name_txt = MY_FONT.render(full_name, True, WHITE)
            # Выводим название строго по центру над хотбаром
            screen.blit(name_txt, (WIDTH // 2 - name_txt.get_width() // 2, start_y - 35))

        # --- ОТРИСОВКА СЕТКИ ЯЧЕЕК ХОТБАРА ---
        for i in range(self.slots_count):
            x = start_x + i * (box_size + spacing)
            y = start_y

            # Проверяем, является ли текущая ячейка активной в руках игрока
            is_active = (i == self.active_slot)
            border_color = BLUE if is_active else PURPLE # Активный слот подсвечиваем синим, остальные — фиолетовым
            bg_color = (65, 65, 75) if is_active else (40, 40, 50) # Активный слот делаем чуть светлее

            # Рисуем подложку ячейки и её рамку (у активного слота рамка толще — 4 пикселя)
            pygame.draw.rect(screen, bg_color, (x, y, box_size, box_size))
            pygame.draw.rect(screen, border_color, (x, y, box_size, box_size), 2 if not is_active else 4)

            slot = self.slots[i]
            # Если в ячейке что-то лежит, выводим содержимое
            if slot['item']:
                item_id = slot['item']
                sprite_to_draw = None
                
                # 1. Приоритетный вариант: пытаемся вытащить готовую текстуру из глобального AssetManager (если он передан)
                if assets:
                    if slot['type'] == 'seed' and hasattr(assets, 'seeds') and item_id in assets.seeds:
                        sprite_to_draw = assets.seeds[item_id]
                    elif slot['type'] == 'crop' and hasattr(assets, 'crops') and item_id in assets.crops:
                        sprite_to_draw = assets.crops[item_id]
                    elif slot['type'] == 'drink':
                        if hasattr(assets, 'drinks') and item_id in assets.drinks:
                            sprite_to_draw = assets.drinks[item_id]
                        elif hasattr(assets, 'images') and item_id in assets.images:
                            sprite_to_draw = assets.images[item_id]

                # 2. Резервный вариант: Если в AssetManager спрайт не нашелся, берем картинку, загруженную локально при старте инвентаря
                if not sprite_to_draw and item_id in self.icons:
                    sprite_to_draw = self.icons[item_id]
                
                # === ОТРИСОВКА КАРТИНКИ ИЛИ ТЕКСТА-ЗАГЛУШКИ ===
                if sprite_to_draw:
                    # Если картинка есть, центрируем её внутри квадрата ячейки
                    icon_x = x + (box_size - self.icon_size[0]) // 2
                    icon_y = y + (box_size - self.icon_size[1]) // 2
                    screen.blit(sprite_to_draw, (icon_x, icon_y))
                else:
                    # Если файла картинки нет, рендерим аккуратный сокращенный текст, чтобы интерфейс не ломался
                    rus_name = ITEM_NAMES.get(item_id, item_id)
                    if len(rus_name) > 8:
                        display_name = rus_name.replace("Семена ", "Сем-") if "Семена" in rus_name else rus_name[:6] + "."
                    else:
                        display_name = rus_name
                    
                    # Напитки подсвечиваем розовым цветом, семена и ягоды — белым
                    text_color = PINK if slot['type'] == 'drink' else WHITE
                    item_txt = INV_FONT.render(display_name, True, text_color)
                    screen.blit(item_txt, (x + (box_size - item_txt.get_width()) // 2, y + 22))
                
                # Выводим количество предметов в правом нижнем углу слота зеленым цветом
                count_txt = UI_FONT.render(str(slot['count']), True, GREEN)
                screen.blit(count_txt, (x + box_size - count_txt.get_width() - 5, y + box_size - 22))

            # Рисуем порядковый номер слота (от 1 до 9) в левом верхнем углу ячейки серым цветом для удобства игрока
            num_txt = INV_FONT.render(str(i+1), True, (160, 160, 160))
            screen.blit(num_txt, (x + 5, y + 3))
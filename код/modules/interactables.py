import pygame
import json
from settings import *

# Класс для интерактивных объектов на карте (верстак, магазин, кровать)
class InteractableObject:
    def __init__(self, x, y, width, height, name, color):
        # Создаем хитбокс объекта (прямоугольник) для обработки коллизий с кроликом
        self.rect = pygame.Rect(x, y, width, height)
        self.name = name                             # Текст подсказки (например, "ВЕРСТАК [E]")
        self.color = color                           # Индивидуальный цвет обводки объекта

    def draw(self, screen):
        # Отрисовка уютных столов: рисуем темную заливку внутри объекта
        pygame.draw.rect(screen, (55, 55, 65), self.rect)
        # Рисуем цветную рамку вокруг стола толщиной в 3 пикселя
        pygame.draw.rect(screen, self.color, self.rect, 3)
        
        # Рендерим текст подсказки стандартным шрифтом интерфейса
        txt = UI_FONT.render(self.name, True, WHITE)
        # Выводим текст ровно по центру под объектом (сдвиг по Y равен: высота объекта + отступ 5 пикселей)
        screen.blit(txt, (self.rect.x + (self.rect.width - txt.get_width())//2, self.rect.y + self.rect.height + 5))


# Менеджер, который расставляет объекты по карте и отвечает за систему сохранений
class BaseManager:
    def __init__(self):
        # Инициализируем объекты и приклеиваем их к самому верху экрана (координата y = 0)
        self.crafting_table = InteractableObject(200, 0, 120, 80, "ВЕРСТАК [E]", PINK)
        self.shop_counter = InteractableObject(550, 0, 150, 80, "МАГАЗИН [E]", BLUE)
        self.bed = InteractableObject(950, 0, 100, 120, "КРОВАТЬ-СЕЙВ [E]", PURPLE)
        
        # Закидываем все объекты в один список, чтобы их было удобно обновлять и рисовать в цикле
        self.objects = [self.crafting_table, self.shop_counter, self.bed]

    def draw(self, screen):
        # Просто пробегаемся по списку и вызываем отрисовку для каждого стола/кровати
        for obj in self.objects:
            obj.draw(screen)

    # Метод сохранения игрового прогресса в файл JSON
    def save_game(self, inventory, farm_manager, quest_stage):
        # Формируем структуру данных (большой словарь) со всеми важными переменными
        save_data = {
            'money': inventory.money,                         # Текущий баланс монет
            'slots': inventory.slots,                         # Содержимое ячеек инвентаря
            'quest_stage': quest_stage,                       # Текущий этап выполнения квеста
            'has_golden_carrot': inventory.has_golden_carrot, # Есть ли у игрока трофейная золотая морковка
            'beds': []                                        # Сюда динамически запишем состояние огорода
        }
        
        # Перебираем все грядки из менеджера фермы и сохраняем состояние каждой
        for bed in farm_manager.beds:
            save_data['beds'].append({
                'is_locked': bed.is_locked,         # Заблокирована грядка или куплена
                'planted_item': bed.planted_item,   # Что на ней растет в данный момент
                'growth_stage': bed.growth_stage    # На какой стадии роста находится культура
            })
        
        # Открываем (или создаем) локальный файл savegame.json для записи текста в кодировке UTF-8
        with open('savegame.json', 'w', encoding='utf-8') as f:
            # indent=4 делает красивую структуру с отступами, чтобы файл можно было легко читать глазами
            json.dump(save_data, f, ensure_ascii=False, indent=4)
        print("Игра сохранена!")

    # Метод загрузки данных при старте игры
    def load_game(self, inventory, farm_manager):
        try:
            # Пытаемся открыть файл сохранений на чтение
            with open('savegame.json', 'r', encoding='utf-8') as f:
                data = json.load(f) # Считываем данные и превращаем JSON обратно в питоновский словарь
                
                # Восстанавливаем параметры игрока и его инвентарь
                inventory.money = data['money']
                inventory.slots = data['slots']
                inventory.has_golden_carrot = data.get('has_golden_carrot', False)
                
                # Поочередно восстанавливаем параметры для каждой грядки на ферме
                for i, bed_data in enumerate(data['beds']):
                    if i < len(farm_manager.beds):
                        farm_manager.beds[i].is_locked = bed_data['is_locked']
                        farm_manager.beds[i].planted_item = bed_data['planted_item']
                        farm_manager.beds[i].growth_stage = bed_data['growth_stage']
            print("Сохранение загружено!")
            # Возвращаем стадию квеста (используем безопасный .get на случай изменения структуры файла)
            return data.get('current_quest', 0)
        except FileNotFoundError:
            # Страховка: если файла сохранения еще нет (первый запуск игры), просто начинаем чистую сессию
            print("Новая игра.")

    # Вспомогательный метод, чтобы быстро считать стадию квеста без полной перезагрузки объектов
    def get_saved_quest_stage(self):
        try:
            with open('savegame.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Возвращаем сохраненный номер квеста, а если ключа нет — по умолчанию 0
                return data.get('quest_stage', 0)
        except (FileNotFoundError, json.JSONDecodeError):
            # Если файла нет или структура повреждена, возвращаем начальный этап (0)
            return 0
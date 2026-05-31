import pygame
from settings import *

class FarmManager:
    def __init__(self):
        # Создаем список, где будут храниться все наши грядки как объекты
        self.beds = []
        rows, cols = 2, 9  # Задаем сетку огорода: 2 строки по 9 грядок в каждой
        start_grid_x, start_grid_y = 1, 6  # Стартовые сдвиги на карте (в плитках/тайлах), чтобы огород стоял в нужном месте
        
        # Запускаем вложенный цикл, чтобы построить сетку грядок
        for r in range(rows):
            for c in range(cols):
                # Одна грядка у нас занимает по размеру 2 на 2 стандартные плитки
                bed_size = TILE_SIZE * 2 
                
                # Пересчитываем координаты сетки в реальные пиксели экрана (умножаем индекс на размер плитки)
                pixel_x = (start_grid_x + c * 2) * TILE_SIZE
                pixel_y = (start_grid_y + r * 2) * TILE_SIZE
        
                # Создаем хитбокс грядки (pygame.Rect) и делаем внутренний отступ по 15 пикселей со всех сторон,
                # чтобы грядки визуально не слипались в одну большую кучу и между ними были тропинки
                rect = pygame.Rect(pixel_x + 15, pixel_y + 15, bed_size - 30, bed_size - 30)

                # Высчитываем порядковый номер грядки в цикле, чтобы заблокировать часть из них.
                # Формула (r * cols + c) превращает двумерные индексы в обычный счет от 0 до 17.
                # Первые 3 грядки (с индексами 0, 1, 2) делаем открытыми (is_locked=False), остальные будут закрыты
                is_locked = True if (r * cols + c) >= 3 else False
                
                # Создаем сам объект грядки GardenBed с полученными координатами и статусом блокировки
                new_bed = GardenBed(rect, is_locked)
                self.beds.append(new_bed)  # Добавляем новую грядку в наш менеджер огорода

    def draw(self, screen):
        # Метод отрисовки: просто пробегаем по всему списку грядок 
        # и вызываем у каждой из них родной метод .draw()
        for new_bed in self.beds:
            new_bed.draw(screen)

    def update(self):
        # Метод обновления логики: каждый кадр пробегаем по грядкам 
        # и вызываем .update(), чтобы у них тикал таймер роста ягод
        for bed in self.beds:
            bed.update()


class GardenBed:
    def __init__(self, rect, is_locked=False):
        self.rect = rect              # Храним прямоугольник (координаты и размеры грядки)
        self.is_locked = is_locked    # Флаг: заблокирована грядка или уже открыта
        self.planted_item = None      # Название того, что тут растет (если пусто — None)
        self.growth_stage = 0         # Текущая стадия роста (0 - семечко, 1 - росток, 2 - созрело)
        self.growth_timer = 0         # Переменная для засекания времени между стадиями
        self.growth_speed = 1000      # Дефолтная скорость, перезапишется из settings при посадке

        # Запоминаем размеры грядки, чтобы подгонять под них текстуры ягод
        rect_size = (rect.width, rect.height)

        # Спрайты самой земли (загружаем и сразу растягиваем под размер грядки)
        self.sprite_locked = pygame.transform.scale(pygame.image.load("sprites/dirt_idle.png").convert_alpha(), rect_size)
        self.sprite_unlocked = pygame.transform.scale(pygame.image.load("sprites/dirt_idle_unlocked.png").convert_alpha(), rect_size)

        # Автоматическая загрузка картинок для всех ягод, чтобы не писать тонну ручного кода
        self.all_plant_sprites = {}
        plant_types = ['strawberry', 'blueberry', 'mint'] # Список наших культур

        for p_type in plant_types:
            try:
                # Для каждой ягоды создаем список из 3-х стадий роста
                self.all_plant_sprites[p_type] = [
                    pygame.transform.scale(pygame.image.load(f"sprites/{p_type}_stage0.png").convert_alpha(), rect_size),
                    pygame.transform.scale(pygame.image.load(f"sprites/{p_type}_stage1.png").convert_alpha(), rect_size),
                    pygame.transform.scale(pygame.image.load(f"sprites/{p_type}_stage2.png").convert_alpha(), rect_size)
                ]
                print(f"Спрайты роста для [{p_type}] успешно загружены!")
            except FileNotFoundError:
                # Страховка на случай, если какая-то картинка потеряется в папке
                print(f"Ошибка: Не удалось найти файлы стадий роста для {p_type}!")

    def plant(self, item_name):
        # Сажать можно только если грядка куплена/открыта и на ней еще ничего не растет
        if not self.is_locked and self.planted_item is None:
            self.planted_item = item_name  # Запоминаем имя посаженной культуры
            self.growth_stage = 0          # Сбрасываем стадию на начальную (семечко)
            self.growth_timer = pygame.time.get_ticks() # Засекаем точное время посадки
            
            # Вытаскиваем индивидуальную скорость роста ягоды из PLANTS_DATA (из settings.py)
            if item_name in PLANTS_DATA:
                self.growth_speed = PLANTS_DATA[item_name]['growth_speed']
                
            print(f"Посадили {item_name}! Скорость роста: {self.growth_speed}мс")

    def update(self):
        # Логика роста: крутится каждый кадр
        # Если грядка не пустая и растение еще не выросло до конца (максимум 2 стадия)
        if self.planted_item and self.growth_stage < 2:
            now = pygame.time.get_ticks() # Смотрим, сколько времени прошло с запуска игры
            # Если разница во времени больше, чем скорость роста этой ягоды — апкаем стадию
            if now - self.growth_timer > self.growth_speed:
                self.growth_stage += 1
                self.growth_timer = now   # Перезапускаем таймер для следующей стадии
                print(f"{self.planted_item} перешло на стадию {self.growth_stage}")

    def draw(self, screen):
        # Отрисовка грядки
        if self.is_locked:
            screen.blit(self.sprite_locked, self.rect) # Рисуем закрытую землю с сорняком
        else:
            screen.blit(self.sprite_unlocked, self.rect) # Рисуем чистую грядку
            
            # Если на грядке что-то посажено — рисуем кустик поверх земли
            if self.planted_item:
                # Проверяем, загрузились ли вообще картинки для этой ягоды
                if self.planted_item in self.all_plant_sprites:
                    # Достаем нужную картинку из списка по индексу текущей стадии (0, 1 или 2)
                    current_sprite = self.all_plant_sprites[self.planted_item][self.growth_stage]
                    screen.blit(current_sprite, self.rect)
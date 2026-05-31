import pygame
from settings import *

# Класс UI-системы: отвечает за отрисовку и логику окон магазина и крафта
class MenuSystem:
    def __init__(self, inventory):
        self.inventory = inventory  # Связываем меню с инвентарем, чтобы проверять деньги и предметы
        self.selected_index = 0     # Индекс текущего выбранного пункта в меню

    # --- МЕНЮ МАГАЗИНА ---
    def draw_shop(self, screen):
        # Эффект затемнения заднего фона (создаем прозрачную поверхность на весь экран)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 10, 20, 230))  # Густой темный цвет с альфа-прозрачностью 230
        screen.blit(overlay, (0, 0))

        # Отрисовка главного заголовка магазина
        title = MY_FONT.render("ТОРГОВЫЙ ПРИЛАВОК", True, BLUE)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 60))

        # Локальный динамический список товаров для вывода на экран
        shop_items = [
            {'id': 'strawberry_seed', 'name': 'Семена Клубники (Купить)', 'price': SEED_PRICES['strawberry_seed'], 'type': 'buy_seed', 'raw': 'strawberry_seed'},
            {'id': 'blueberry_seed', 'name': 'Семена Голубики (Купить)', 'price': SEED_PRICES['blueberry_seed'], 'type': 'buy_seed', 'raw': 'blueberry_seed'},
            {'id': 'mint_seed', 'name': 'Семена Мяты (Купить)', 'price': SEED_PRICES['mint_seed'], 'type': 'buy_seed', 'raw': 'mint_seed'},
            {'id': 'strawberry_mojito', 'name': 'Продать: Клубничный Мохито', 'price': DRINK_PRICES['strawberry_mojito'], 'type': 'sell_drink', 'raw': 'strawberry_mojito'},
            {'id': 'blueberry_fresh', 'name': 'Продать: Черничный Фреш', 'price': DRINK_PRICES['blueberry_fresh'], 'type': 'sell_drink', 'raw': 'blueberry_fresh'},
            {'id': 'mint_tonic', 'name': 'Продать: Мятный Тоник', 'price': DRINK_PRICES['mint_tonic'], 'type': 'sell_drink', 'raw': 'mint_tonic'}
        ]

        # ГЛАВНЫЙ КВЕСТ ИГРЫ: Если золотая морковка еще не куплена, добавляем её как финальный товар
        if not self.inventory.has_golden_carrot:
            shop_items.append({
                'id': 'golden_carrot', 
                'name': 'КУПИТЬ ЗОЛОТУЮ МОРКОВКУ', 
                'price': GOLDEN_CARROT_PRICE, 
                'type': 'buy_trophy', 
                'raw': 'golden_carrot'
            })

        # Защита от выхода индекса за пределы (ограничиваем его через остаток от деления на длину списка)
        self.selected_index = self.selected_index % len(shop_items)

        # Отрисовываем строчки товаров в цикле
        for i, item in enumerate(shop_items):
            is_sel = (i == self.selected_index)  # Проверяем, выбрана ли текущая строка игроком
            color = BLUE if is_sel else WHITE    # Подсвечиваем выбранный пункт синим, остальные — белым
            prefix = " > " if is_sel else "   "  # Добавляем стрелочку-указатель для активного пункта
            
            # Формируем красивую строку: Название — Цена монеты
            txt = MY_FONT.render(f"{prefix}{item['name']} — {item['price']} монеты", True, color)
            screen.blit(txt, (150, 160 + i * 60)) # Каждый следующий пункт сдвигаем по Y на 60 пикселей вниз

        # Отображение кошелька игрока в правом верхнем углу меню
        money_txt = MY_FONT.render(f"Твой баланс: {self.inventory.money} монет", True, PINK)
        screen.blit(money_txt, (WIDTH - 400, 160))
        
        # Навигационная подсказка по управлению внизу экрана
        info_txt = UI_FONT.render("[Вверх/Вниз] - Выбор | [Enter] - Торговать | [ESC] - Выйти", True, (150, 150, 150))
        screen.blit(info_txt, (150, HEIGHT - 100))

        return shop_items # Возвращаем собранный список товаров для обработки нажатий

    # Обработка нажатий клавиш внутри магазина
    def handle_shop_input(self, event, shop_items):
        if event.type == pygame.KEYDOWN:
            # Навигация по пунктам (Вверх / W или Вниз / S)
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.selected_index -= 1
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.selected_index += 1
            # Подтверждение сделки по нажатию на ENTER
            elif event.key == pygame.K_RETURN:
                item = shop_items[self.selected_index] # Берем данные подсвеченного товара
                
                # Логика 1: Покупка семян
                if item['type'] == 'buy_seed':
                    if self.inventory.money >= item['price']: # Проверяем, хватает ли монет
                        # Пытаемся добавить в инвентарь. Если место есть — списываем деньги
                        if self.inventory.add_item(item['raw'], 'seed', 1):
                            self.inventory.money -= item['price']
                            print(f"Куплено: {item['name']}")
                            
                # Логика 2: Продажа готовых напитков
                elif item['type'] == 'sell_drink':
                    if self.inventory.get_item_count(item['raw']) > 0: # Проверяем наличие напитка в сумке
                        self.inventory.remove_item(item['raw'], 1)     # Удаляем 1 штуку из инвентаря
                        self.inventory.money += item['price']          # Начисляем монеты за продажу
                        print(f"Продано: {item['name']}")
                        
                # Логика 3: Покупка финального трофея (Победа в игре)
                elif item['type'] == 'buy_trophy':
                    if self.inventory.money >= item['price']:
                        self.inventory.money -= item['price']
                        self.inventory.has_golden_carrot = True        # Активируем флаг прохождения игры
                        print("УРА! Вы купили Золотую Морковку!")


    # --- МЕНЮ КРАФТА (ПРИГОТОВЛЕНИЯ НАПИТКОВ) ---
    def draw_crafting(self, screen):
        # Пастельный темно-серый оверлей для экрана готовки
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((45, 45, 55, 240)) 
        screen.blit(overlay, (0, 0))

        # Заголовок меню крафта
        title = MY_FONT.render("СТЕНД ПРИГОТОВЛЕНИЯ НАПИТКОВ", True, PINK)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 60))

        # Защита от выхода индекса за границы глобального списка рецептов RECIPES
        self.selected_index = self.selected_index % len(RECIPES)

        # Отрисовка доступных рецептов
        for i, recipe in enumerate(RECIPES):
            is_sel = (i == self.selected_index)
            color = PINK if is_sel else WHITE
            prefix = " > " if is_sel else "   "

            # Отрисовываем название напитка
            txt = MY_FONT.render(f"{prefix}{recipe['name']}", True, color)
            screen.blit(txt, (150, 180 + i * 90)) # Шаг смещения строк — 90 пикселей

            # --- Формирование строки ингредиентов под названием рецепта ---
            ing_str = "Нужно: "
            for ing, count in recipe['ingredients'].items():
                have = self.inventory.get_item_count(ing)   # Сколько ягод/мяты сейчас в сумке
                rus_ing = ITEM_NAMES.get(ing, ing)          # Переводим техническое имя в русское
                ing_str += f"{rus_ing} ({have}/{count})   " # Склеиваем в формат: "Мята (2/3)"
                
            # Отрисовываем строчку с ингредиентами аккуратным серым цветом чуть ниже названия
            ing_txt = UI_FONT.render(ing_str, True, (180, 180, 180))
            screen.blit(ing_txt, (190, 180 + i * 90 + 35))

        # Подсказка по управлению для крафта
        info_txt = UI_FONT.render("[Вверх/Вниз] - Выбор | [Enter] - Создать напиток | [ESC] - Выйти", True, (170, 170, 170))
        screen.blit(info_txt, (150, HEIGHT - 100))

    # Обработка нажатий клавиш внутри меню крафта
    def handle_crafting_input(self, event):
        if event.type == pygame.KEYDOWN:
            # Листание рецептов вверх-вниз
            if event.key == pygame.K_UP or event.key == pygame.K_w:
                self.selected_index -= 1
            elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.selected_index += 1
            # Попытка крафта при нажатии ENTER
            elif event.key == pygame.K_RETURN:
                recipe = RECIPES[self.selected_index % len(RECIPES)] # Получаем выбранный рецепт
                
                # Алгоритм проверки наличия ресурсов
                can_craft = True
                for ing, count in recipe['ingredients'].items():
                    # Если какого-то ингредиента в инвентаре меньше, чем требует рецепт
                    if self.inventory.get_item_count(ing) < count:
                        can_craft = False # Крафтить нельзя
                        break
                
                # Если все проверки пройдены и ресурсов хватает
                if can_craft:
                    # Сначала циклом изымаем (удаляем) все нужные ингредиенты из сумки
                    for ing, count in recipe['ingredients'].items():
                        self.inventory.remove_item(ing, count)
                    # Затем добавляем 1 готовый напиток в инвентарь игрока
                    self.inventory.add_item(recipe['id'], 'drink', 1)
                    print(f"Приготовлено: {recipe['name']}!")
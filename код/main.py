import pygame
import sys
from settings import *
from modules.player import Player
from modules.farm import FarmManager
from modules.inventory import Inventory
from modules.interactables import BaseManager
from modules.menus import MenuSystem
from modules.assets import AssetManager

class Game:
    def __init__(self):
        # Инициализация движка Pygame и создание игрового окна
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Уютный Кролик: Маленькая Ферма")
        self.clock = pygame.time.Clock()

        # Загрузка централизованного менеджера ассетов (спрайты, текстуры)
        self.assets = AssetManager()

        # Инициализация независимых игровых подсистем (модулей)
        self.player = Player()
        self.farm = FarmManager()
        self.inventory = Inventory()
        self.base = BaseManager()
        self.menus = MenuSystem(self.inventory) # Передаем инвентарь в меню для интеграции с экономикой

        # --- ИГРОВЫЕ СОСТОЯНИЯ  ---
        # Менеджер экранов: "MAIN_MENU", "WORLD", "SHOP", "CRAFTING"
        self.state = "MAIN_MENU"  
        self.menu_selection = 0   # Переключатель пунктов главного меню: 0 - продолжить, 1 - заново
        
        self.running = True       # Флаг работы главного цикла приложения
        self.paused = False       # Флаг паузы внутри игрового мира
        self.show_help = False    # Флаг отображения оверлея справки [I]
        
        # Таймеры системных уведомлений
        self.save_text_timer = 0  # Сколько кадров показывать надпись "СОХРАНЕНО!"
        
        # --- СИСТЕМА ОБУЧАЮЩИХ КВЕСТОВ ---
        # Этапы: 0-посадка, 1-сбор, 2-крафт, 3-продажа, 4-триумф, 5-скрыто
        self.quest_stage = self.base.get_saved_quest_stage()
        self.quest_timer = 0      # Таймер для автоматического закрытия финальной плашки квеста
        self.last_money = self.inventory.money  # Фиксация баланса для отслеживания факта продажи товара

        # Подготовка фоновой текстуры земли/травы (оптимизируем под формат экрана)
        self.grass_img = pygame.image.load("sprites/grass_classic.png").convert()
        self.grass_img = pygame.transform.scale(self.grass_img, (TILE_SIZE, TILE_SIZE))

        # Инициализация фоновой музыки
        pygame.mixer.music.load('music/Sunday_Morning_Pages.ogg')
        # Запускаем на бесконечный повтор (-1 означает бесконечность)
        pygame.mixer.music.play(-1)
        # Делаем ее потише
        pygame.mixer.music.set_volume(0.2)

    def handle_events(self):
        # ОСОБЕННОСТЬ АРХИТЕКТУРЫ: Если открыт магазин, нам нужно выдернуть из draw_shop() 
        # динамический список товаров, чтобы handle_shop_input понимал, на какой строчке нажат Enter.
        shop_items = []
        if self.state == "SHOP":
            shop_items = self.menus.draw_shop(self.screen)

        for event in pygame.event.get():
            # Обработка закрытия окна приложения на «крестик»
            if event.type == pygame.QUIT:
                self.running = False

            # --- ЛОГИКА 1: ВВОД В ГЛАВНОМ МЕНЮ ---
            if self.state == "MAIN_MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_UP, pygame.K_w]:
                        self.menu_selection = 0  # Подсветить "Продолжить"
                    elif event.key in [pygame.K_DOWN, pygame.K_s]:
                        self.menu_selection = 1  # Подсветить "Начать заново"
                    elif event.key == pygame.K_RETURN:
                        if self.menu_selection == 0:
                            # Загружаем файлы сохранения в инвентарь и ферму
                            self.base.load_game(self.inventory, self.farm)
                            self.menus.inventory = self.inventory
                            self.last_money = self.inventory.money
                            self.state = "WORLD"
                        elif self.menu_selection == 1:
                            self.state = "WORLD" 
                            self.quest_stage = 0    # Стартуем с чистого листа
                continue # Полностью блокируем прочие проверки, пока игрок в главном меню

            # --- ЛОГИКА 2: ВВОД В РЕЖИМЕ ПАУЗЫ ---
            if self.paused:
                if event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_KP_ENTER]:
                        self.paused = False  # Снять с паузы
                    elif event.key == pygame.K_q:
                        self.running = False  # Экстренный выход из игры
                continue  # Блокируем геймплей, пока Кролик «пьет чай» на паузе

            # --- ЛОГИКА 3: ГЛОБАЛЬНЫЕ ГЕЙМПЛЕЙНЫЕ НАЖАТИЯ КЛАВИШ ---
            if event.type == pygame.KEYDOWN:
                
                # Переключатель окна справки [I] работает из любого геймплейного экрана
                if event.key == pygame.K_i:
                    self.show_help = not self.show_help
                    continue

                # Выход из интерфейсов торговца/верстака обратно в мир, либо вызов паузы
                if event.key == pygame.K_ESCAPE:
                    if self.state in ["CRAFTING", "SHOP"]:
                        self.state = "WORLD"
                    else:
                        self.paused = True

                # Цифры [1-9] — Быстрое переключение активной ячейки хотбара инвентаря
                elif self.state == "WORLD" and event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9]:
                    slot_idx = event.key - pygame.K_1
                    if slot_idx < self.inventory.slots_count:
                        self.inventory.active_slot = slot_idx

                # Клавиша действия [E] — Главный триггер взаимодействия с окружением
                elif event.key == pygame.K_e and self.state == "WORLD" and not self.show_help:
                    
                    # Точка интереса: Верстак для крафта напитков
                    if self.player.rect.colliderect(self.base.crafting_table.rect):
                        self.state = "CRAFTING"
                        continue
                    
                    # Точка интереса: Торговый прилавок лесных соседей
                    if self.player.rect.colliderect(self.base.shop_counter.rect):
                        self.state = "SHOP"
                        continue
                    
                    # Точка интереса: Кровать (Механика ручного сохранения прогресса)
                    if self.player.rect.colliderect(self.base.bed.rect):
                        self.base.save_game(self.inventory, self.farm, self.quest_stage)
                        self.save_text_timer = 90  # Активируем рендер надписи на 1.5 секунды (90 кадров при 60 FPS)
                        continue

                    # Проверка коллизий Кролика с грядками на фермерском поле
                    for bed in self.farm.beds:
                        if self.player.rect.colliderect(bed.rect):
                            
                            # Действие А: Выкуп заблокированной грядки за монеты
                            if bed.is_locked:
                                if self.inventory.money >= BED_UNLOCK_PRICE:
                                    self.inventory.money -= BED_UNLOCK_PRICE
                                    bed.is_locked = False
                                    print("Ура! Грядка успешно выкуплена!")
                                else:
                                    print("Недостаточно монет для покупки этой грядки!")
                            
                            # Действие Б: Посадка семян, если они выбраны в руках и грядка пуста
                            elif bed.planted_item is None:
                                active_slot = self.inventory.slots[self.inventory.active_slot]
                                if active_slot['item'] and active_slot['type'] == 'seed':
                                    seed_name = self.inventory.consume_active_item() # Удаляем семечко из сумки
                                    crop_name = seed_name.replace('_seed', '')     # Превращаем техническое имя в имя растения
                                    bed.plant(crop_name)                           # Сажаем
                                    
                                    # Продвижение по цепочке квестов (Шаг 1 выполнен)
                                    if self.quest_stage == 0:
                                        self.quest_stage = 1
                            
                            # Действие В: Бережный сбор созревшего урожая (Финальная стадия роста)
                            elif bed.growth_stage == 2:
                                crop = bed.planted_item
                                if self.inventory.add_item(crop, 'crop', 1):       # Кладем плод в инвентарь
                                    bed.planted_item = None                        # Обнуляем грядку
                                    bed.growth_stage = 0
                                    
                                    # Продвижение по цепочке квестов (Шаг 2 выполнен)
                                    if self.quest_stage == 1:
                                        self.quest_stage = 2
                                else:
                                    print("Инвентарь заполнен!")

            # Перенаправление обработки ввода во внутренние менеджеры меню, если открыты соответствующие стейты
            if self.state == "CRAFTING":
                self.menus.handle_crafting_input(event)
            elif self.state == "SHOP":
                self.menus.handle_shop_input(event, shop_items)
    
    def update(self):
        # Математические расчеты и обновление логики происходят ТОЛЬКО внутри активного игрового мира
        if not self.paused and self.state == "WORLD" and not self.show_help:
            self.farm.update()   # Симуляция таймеров роста растений на грядках
            
            # --- РАСЧЕТ ДВИЖЕНИЯ И КОЛЛИЗИЙ ---
            old_pos = self.player.rect.copy() # Делаем слепок старых координат на случай столкновения
            self.player.handle_movement()     # Вызываем физический сдвиг Кролика

            # Защита от прохождения сквозь стены/объекты: Если куплен финальный трофей и Кролик в него врезался
            if self.inventory.has_golden_carrot:
                if self.player.rect.colliderect(TROPHY_RECT):
                    self.player.rect = old_pos # Принудительно отбрасываем назад (эффект твердого тела)
            
            # Отсчет времени отображения плашки сохранения
            if self.save_text_timer > 0:
                self.save_text_timer -= 1
                
            # --- АВТОМАТИЧЕСКИЙ ТРЕКИНГ ТЕКУЩИХ КВЕСТОВ ---
            if self.quest_stage == 2:
                # Если игрок должен скрафтить напиток, проверяем его сумку на наличие типов 'drink'
                for slot in self.inventory.slots:
                    if slot['item'] and slot['type'] not in ['seed', 'crop']:
                        self.quest_stage = 3  # Напиток найден, переводим на стадию продажи
                        
            elif self.quest_stage == 3:
                # Если текущий баланс кошелька стал больше зафиксированного ранее — значит, была успешная продажа
                if self.inventory.money > self.last_money:
                    self.quest_stage = 4  
                    self.quest_timer = 180  # Активируем показ поздравительной плашки на 3 секунды (180 кадров)
                    
            elif self.quest_stage == 4:
                if self.quest_timer > 0:
                    self.quest_timer -= 1
                else:
                    self.quest_stage = 5  # Обучение полностью стирается с экрана, давая свободу действий
            
            # Обновляем маркер баланса для корректной дельты на следующем кадре цикла
            self.last_money = self.inventory.money

    def draw(self):
        # Если открыто главное меню — отрисовываем исключительно его сцену
        if self.state == "MAIN_MENU":
            self.draw_main_menu()
            pygame.display.flip()
            return
        
        # 1. СЛОЙ 0 (НИЖНИЙ): Циклическая укладка бесшовной плитки травы на весь экран
        for x in range(0, WIDTH, TILE_SIZE):
            for y in range(0, HEIGHT, TILE_SIZE):
                self.screen.blit(self.grass_img, (x, y))
        
        # 2. СЛОЙ 1 (ИГРОВОЙ МИР): Отрисовка сущностей, если мы находимся на полянке
        if self.state == "WORLD":
            self.base.draw(self.screen)     # Верстак, кровать, прилавок
            self.farm.draw(self.screen)     # Рендеринг грядок и текстур овощей/ягод
            self.player.draw(self.screen)   # Отрисовка спрайта Кролика

            # --- ОТРИСОВКА ФИНАЛЬНОГО ТРОФЕЯ ---
            if self.inventory.has_golden_carrot:
                trophy_img = self.assets.images.get('golden_trofei')
                if trophy_img:
                    # Масштабируем картинку строго под габариты константы из настроек
                    scaled_img = pygame.transform.scale(trophy_img, (TROPHY_SIZE, TROPHY_SIZE))
                    self.screen.blit(scaled_img, (TROPHY_RECT.x, TROPHY_RECT.y))
                else:
                    # Резервный графический примитив (золотой квадрат), если ассет не загрузился
                    pygame.draw.rect(self.screen, (255, 215, 0), TROPHY_RECT)
                
                t_txt = UI_FONT.render("СТАТУЯ МОРКОВКИ", True, WIN_GOLD)
                self.screen.blit(t_txt, (WIDTH // 2 - t_txt.get_width() // 2, HEIGHT // 2 - 70))
            
            # --- ОТРИСОВКА ПЛАШКИ СОХРАНЕНИЯ РЯДОМ С КРОВАТЬЮ ---
            if self.save_text_timer > 0:
                save_msg = MY_FONT.render("СОХРАНЕНО!", True, (110, 240, 110))
                msg_x = self.base.bed.rect.right + 15
                msg_y = self.base.bed.rect.top + 15
                
                bg_rect = pygame.Rect(msg_x - 10, msg_y - 6, save_msg.get_width() + 20, save_msg.get_height() + 12)
                pygame.draw.rect(self.screen, (45, 35, 30), bg_rect)
                pygame.draw.rect(self.screen, (220, 190, 160), bg_rect, 2)
                self.screen.blit(save_msg, (msg_x, msg_y))
            
            # --- ОТРИСОВКА ВЕРХНЕГО ХЕДЕРА С КВЕСТАМИ ---
            if self.quest_stage < 5:
                quest_headers = [
                    "ОБУЧЕНИЕ (1/4): ПОСАДИ СЕМЕЧКО ИЗ СУМКИ НА ГРЯДКУ НАЖАВ [E]",
                    "ОБУЧЕНИЕ (2/4): ПОДОЖДИ СОЗРЕВАНИЯ И СОБЕРИ УРОЖАЙ НАЖАВ [E]",
                    "ОБУЧЕНИЕ (3/4): ПОДОЙДИ К ВЕРСТАКУ В ДОМЕ И СВАРИ НАПИТОК НА [E]",
                    "ОБУЧЕНИЕ (4/4): ОТКРОЙ ПРИЛАВОК НА [E] И ПРОДАЙ НАПИТОК СОСЕДЯМ",
                    "ОБУЧЕНИЕ ЗАВЕРШЕНО! СВОБОДНО РАЗВИВАЙ СВОЙ САД КАК ХОЧЕШЬ"
                ]
                quest_color = (245, 210, 120) if self.quest_stage < 4 else (130, 230, 130)
                quest_txt = MY_FONT.render(quest_headers[self.quest_stage], True, quest_color)
                
                quest_bg = pygame.Rect(WIDTH // 2 - quest_txt.get_width() // 2 - 20, 15, quest_txt.get_width() + 40, 40)
                pygame.draw.rect(self.screen, (45, 35, 30), quest_bg)
                pygame.draw.rect(self.screen, (220, 190, 160), quest_bg, 2)
                self.screen.blit(quest_txt, (WIDTH // 2 - quest_txt.get_width() // 2, 23))

            # --- ИНФОРМАЦИОННЫЙ UI И ХОТБАР ИНВЕНТАРЯ ---
            money_txt = MY_FONT.render(f"Кошелёк: {self.inventory.money} монет", True, WHITE)
            if not self.inventory.has_golden_carrot:
                goal_txt = MY_FONT.render(f"Мечта: Собрать {GOLDEN_CARROT_PRICE} монет и купить Золотую Морковку у торговца!", True, WHITE)
            else:
                goal_txt = MY_FONT.render("Ура! Мечта Кролика сбылась! Золотая Морковка сияет на полянке!", True, (245, 200, 90))
            hint_txt = UI_FONT.render("Нажмите [I] — Справка и Смысл игры", True, WHITE)
            
            self.screen.blit(money_txt, (20, 110))
            self.screen.blit(goal_txt, (20, 140))
            self.screen.blit(hint_txt, (20, 170)) 
            
            self.inventory.draw(self.screen, self.assets) # Отрисовка нижних ячеек инвентаря

        # 3. СЛОЙ 2 (ПОЛНОЭКРАННЫЕ ОКНА ИНТЕРФЕЙСОВ)
        elif self.state == "CRAFTING":
            self.menus.draw_crafting(self.screen)
        elif self.state == "SHOP":
            self.menus.draw_shop(self.screen)

        # 4. СЛОЙ 3 (СВЕРХ-ОФОРМЛЕНИЕ): Полупрозрачные оверлеи паузы или книги справок
        if self.paused:
            self.draw_pause_menu()
        if self.show_help:
            self.draw_help_menu()

        # Публикация готового кадра на монитор игрока
        pygame.display.flip()

    def draw_main_menu(self):
        # Заливка фона и отрисовка декоративной рамки
        self.screen.fill((45, 35, 30))
        pygame.draw.rect(self.screen, (220, 190, 160), (150, 100, WIDTH - 300, HEIGHT - 200), 4)

        title = MY_FONT.render("УЮТНЫЙ КРОЛИК", True, (245, 210, 120))
        subtitle = UI_FONT.render("Маленькая домашняя ферма", True, (220, 190, 160))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 160))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 210))

        # Высчитываем цвета пунктов в зависимости от текущего выбора селектора
        color_continue = (245, 210, 120) if self.menu_selection == 0 else (170, 160, 150)
        color_new = (245, 210, 120) if self.menu_selection == 1 else (170, 160, 150)

        txt_continue = MY_FONT.render("  Продолжить историю" if self.menu_selection != 0 else "-->Продолжить историю", True, color_continue)
        txt_new = MY_FONT.render("  Начать заново" if self.menu_selection != 1 else "-->Начать заново", True, color_new)

        self.screen.blit(txt_continue, (WIDTH // 2 - txt_continue.get_width() // 2, 330))
        self.screen.blit(txt_new, (WIDTH // 2 - txt_new.get_width() // 2, 390))

        footer = UI_FONT.render("Используйте стрелочки [Вверх / Вниз] и кнопку [ENTER]", True, (140, 125, 115))
        self.screen.blit(footer, (WIDTH // 2 - footer.get_width() // 2, HEIGHT - 160))

    def draw_pause_menu(self):
        # Затемнение игрового поля с использованием альфа-канала (прозрачности)
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((35, 25, 20, 200)) 
        self.screen.blit(overlay, (0, 0))

        box_w, box_h = 440, 240
        box_x = WIDTH // 2 - box_w // 2
        box_y = HEIGHT // 2 - box_h // 2

        pygame.draw.rect(self.screen, (55, 45, 40), (box_x, box_y, box_w, box_h))
        pygame.draw.rect(self.screen, (220, 190, 160), (box_x, box_y, box_w, box_h), 3)

        pause_title = MY_FONT.render("ВРЕМЯ ОТДЫХА", True, (245, 210, 120))
        pause_subtitle = UI_FONT.render("Кролик пьет чай и считает облака...", True, (180, 165, 150))
        pause_resume = UI_FONT.render("[ESC] или [ENTER] — вернуться в сад", True, WHITE)
        pause_quit = UI_FONT.render("[Q] — выйти из игры", True, (240, 130, 130))

        self.screen.blit(pause_title, (WIDTH // 2 - pause_title.get_width() // 2, box_y + 30))
        self.screen.blit(pause_subtitle, (WIDTH // 2 - pause_subtitle.get_width() // 2, box_y + 80))
        self.screen.blit(pause_resume, (WIDTH // 2 - pause_resume.get_width() // 2, box_y + 135))
        self.screen.blit(pause_quit, (WIDTH // 2 - pause_quit.get_width() // 2, box_y + 180))

    def draw_help_menu(self):
        # Глубокое пастельное перекрытие для комфортного чтения текста справки
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((45, 35, 30, 245)) 
        self.screen.blit(overlay, (0, 0))

        pygame.draw.rect(self.screen, (220, 190, 160), (100, 50, WIDTH - 200, HEIGHT - 100), 3)

        title = MY_FONT.render("ПОДСКАЗКИ ДЛЯ МАЛЕНЬКОГО КРОЛИКА", True, (240, 200, 160))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        # --- Текстовый блок сюжета ---
        story_title = UI_FONT.render("ДОБРАЯ ИСТОРИЯ И СМЫСЛ ИГРЫ", True, (245, 210, 120))
        self.screen.blit(story_title, (140, 140))
        
        story_lines = [
            "Вы играете за пушистого Кролика, который ухаживает за своим маленьким тихим садом.",
            "Ваша цель — выращивать сочные ягоды и ароматную мяту на грядках у дома.",
            "На верстаке из собранного урожая можно приготовить полезные и вкусные напитки.",
            "Оставляйте готовые напитки на прилавке — лесные соседи с радостью забирают их",
            "и оставляют вам монетки. Накопите на заветную Золотую Морковку (10,000 монет),",
            "чтобы поставить красивый памятник-трофей в самом центре своей полянки!"
        ]
        for idx, line in enumerate(story_lines):
            line_txt = UI_FONT.render(line, True, (240, 235, 220))
            self.screen.blit(line_txt, (140, 175 + idx * 28))

        # --- Текстовый блок управления ---
        ctrl_title = UI_FONT.render("КАК УХАЖИВАТЬ ЗА САДОМ (УПРАВЛЕНИЕ)", True, (140, 200, 240))
        self.screen.blit(ctrl_title, (140, 380))

        ctrl_lines = [
            "[W, A, S, D] или [Стрелочки] — Уютное перемещение Кролика по полянке.",
            "[1] - [9] — Выбрать предмет в сумке (нижний хотбар инвентаря).",
            "[E] — Открыть Верстак для готовки, заглянуть в Магазинчик или лечь в Кровать (Сохранение).",
            "[E] на пустой грядке — Посадить выбранное в руках семечко.",
            "[E] на созревшей грядке (3 стадия) — Бережно собрать спелый урожай.",
            "[E] на заросшей грядке — Расчистить землю под посадку (стоит 150 монет).",
            "[ESC] — Закрыть любое меню или поставить игру на паузу.",
            "[I] — Закрыть это окошко справки и вернуться в сад."
        ]
        for idx, line in enumerate(ctrl_lines):
            line_txt = UI_FONT.render(line, True, (240, 235, 220))
            self.screen.blit(line_txt, (140, 415 + idx * 28))

        footer = UI_FONT.render("Нажмите [I], чтобы вернуться к любимым грядкам", True, (240, 200, 160))
        self.screen.blit(footer, (WIDTH // 2 - footer.get_width() // 2, HEIGHT - 90))

# --- ТОЧКА ВХОДА В ИГРУ (START) ---
if __name__ == "__main__":
    game = Game()
    # Главный бесконечный цикл игры
    while game.running:
        game.handle_events() # 1. Мониторинг клавиатуры и мыши
        game.update()        # 2. Пересчет физики, таймеров и логики
        game.draw()          # 3. Графический вывод слоев на экран
        game.clock.tick(FPS) # 4. Жесткая фиксация кадровой частоты (FPS)
    
    pygame.quit()            # Корректное освобождение памяти при выходе
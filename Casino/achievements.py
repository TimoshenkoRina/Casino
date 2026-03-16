import json
import os

class SimpleAchievements:
    """Отслеживает статистику игр и разблокирует достижения при выполнении условий"""

    def __init__(self):
        self.file = "achievements.json"  # Имя файла в формате json для хранения данных
        self.achievements = self.load_achievements()# Загружаем достижения
        self.achievements_list = self.define_achievements()# Определяем все доступные достижения

    def define_achievements(self):
        """Словарь достижений"""
        return {
            "first_game": {
                "name": "Первая игра",  # Название для отображения
                "desc": "Сыграть первую игру",  # Описание условия
                "required": 1,  # Требуемое значение для разблокировки
                "stat_key": "total_games"  # Ключ статистики для проверки
            },
            "high_roller": {
                "name": "Крупный игрок",
                "desc": "Выиграть 500+ за одну игру",
                "required": 500,
                "stat_key": "biggest_win"
            },
            "blackjack_5": {
                "name": "Любитель 21",
                "desc": "Сыграть 5 раз в блэкджек",
                "required": 5,
                "stat_key": "blackjack_games"
            },
            "roulette_wins_3": {
                "name": "Удачливый в рулетке",
                "desc": "Выиграть 3 раза в рулетку",
                "required": 3,
                "stat_key": "roulette_wins"
            },
            "chests_wins_3": {
                "name": "Удачливый в сундуках",
                "desc": "Выиграть 3 раза в сундучки",
                "required": 3,
                "stat_key": "chests_wins"
            },
            "comeback": {
                "name": "Возвращение",
                "desc": "Выиграть при балансе < 100",
                "required": 1,
                "stat_key": "comeback_wins"
            },
            "rich": {
                "name": "Богач",
                "desc": "Накопить 3000",
                "required": 3000,
                "stat_key": "highest_balance"
            }
        }

    def load_achievements(self):
        """Загружает данные о достижениях из json файла"""
        if os.path.exists(self.file): # Проверяем, существует ли файл с данными
            with open(self.file, 'r') as f: #Открываем файл для чтения
                data = json.load(f)# Парсим json и загружаем данные
                return data
        return self.create_new_data() # Если файл не существует, то создаем новый

    def create_new_data(self):
        """Создаёт новую структуру данных для хранения достижений и статистики"""
        return {
            "unlocked": [], # Список ID разблокированных достижений
            "stats": {
                "total_games": 0,  # Всего сыгранных игр
                "total_wins": 0,  # Всего побед
                "total_losses": 0,  # Всего поражений
                "total_draws": 0,  # Всего ничьих
                "biggest_win": 0,  # Максимальный выигрыш за одну игру
                "highest_balance": 0,  # Самый высокий баланс когда-либо

                "blackjack_games": 0,  # Игр сыграно
                "blackjack_wins": 0,  # Побед

                "slots_games": 0,  # Игр сыграно
                "slots_wins": 0,  # Побед
                "slots_jackpots": 0,  # Джекпотов выбито

                "roulette_games": 0,  # Игр сыграно
                "roulette_wins": 0,  # Побед

                "chests_games": 0,  # Игр сыграно
                "chests_wins": 0,  # Побед

                "comeback_wins": 0,  # Побед с низкого баланса
            }
        }

    def save(self):
        """Сохраняет текущее состояние достижений и статистики в json файл"""
        with open(self.file, 'w') as f:# Открываем файл для записи
            json.dump(self.achievements, f)
        return True

    def record_game(self, game_type, result, start_balance, end_balance, **kwargs):
        """Записывает результат одной игры в статистику и проверяет новые достижения"""
        # Вычисляем прибыль или убыток от игры
        profit = end_balance - start_balance

        self.achievements["stats"]["total_games"] += 1

        # Обрабатываем результат игры
        if result == "win":
            self.achievements["stats"]["total_wins"] += 1# Если игрок выиграл

            if profit > self.achievements["stats"]["biggest_win"]:# Обновляем максимальный выигрыш
                self.achievements["stats"]["biggest_win"] = profit

            if start_balance < 100:
                self.achievements["stats"]["comeback_wins"] += 1# Увеличиваем счётчик возвращений

        elif result == "loss":
            self.achievements["stats"]["total_losses"] += 1
        elif result == "draw":
            self.achievements["stats"]["total_draws"] += 1

        game_key = f"{game_type}_games"

        if game_key in self.achievements["stats"]:
            self.achievements["stats"][game_key] += 1# Увеличиваем счётчик игр для этого типа

            if result == "win":
                win_key = f"{game_type}_wins"
                if win_key in self.achievements["stats"]:
                    self.achievements["stats"][win_key] += 1

        if game_type == "slots" and kwargs.get("jackpot", False):
            self.achievements["stats"]["slots_jackpots"] += 1

        if end_balance > self.achievements["stats"]["highest_balance"]:
            self.achievements["stats"]["highest_balance"] = end_balance

        new_achievements = self.check_achievements()
        self.save()

        return new_achievements

    def check_achievements(self):
        """Проверяет условия всех достижений и разблокирует новые.
        Выводит уведомления о разблокировке в консоль"""
        new_achievements = []# Список для хранения новых достижений

        # Перебираем все доступные достижения
        for ach_id, ach_info in self.achievements_list.items():
            if ach_id not in self.achievements["unlocked"]:# Проверяем, не было ли достижение разблокировано ранее
                if self.is_achievement_unlocked(ach_id, ach_info):# Проверяем условие разблокировки
                    self.achievements["unlocked"].append(ach_id)# Добавляем ID достижения в список разблокированных

                    # Добавляем метаданные в список новых достижений
                    new_achievements.append(ach_info)
                    print(f"У вас новое достижение!\n Проверьте профиль!")

        return new_achievements

    def is_achievement_unlocked(self, ach_id, ach_info):
        """Проверяет, выполнено ли условие конкретного достижения"""
        stats = self.achievements["stats"]
        stat_key = ach_info["stat_key"]
        required = ach_info["required"]

        if ach_id == "all_games":
            all_game_types = ["blackjack", "slots", "roulette", "chests"]
            games_played = sum(1 for game in all_game_types if stats.get(f"{game}_games", 0) > 0)
            return games_played >= required

        return stats.get(stat_key, 0) >= required

    def show_stats(self):
        """Выводит полную статистику игрока и прогресс по достижениям в консоль"""
        print(f"\nПрогресс: {len(self.achievements["unlocked"])}/{len(self.achievements_list)} достижений")
        print(f"\nОбщая статистика:")
        print(f"  Всего игр: {self.achievements["stats"]['total_games']}")
        print(f"  Побед: {self.achievements["stats"]['total_wins']}")
        print(f"  Поражений: {self.achievements["stats"]['total_losses']}")
        print(f"  Ничьих: {self.achievements["stats"]['total_draws']}")
        print(f"  Крупнейший выигрыш: {self.achievements["stats"]['biggest_win']}")
        print(f"  Максимальный баланс: {self.achievements["stats"]['highest_balance']}")

        if len(self.achievements["unlocked"]) > 0:
            print(f"\nРазблокированные достижения:")
            for ach_id in self.achievements["unlocked"]:# Перебираем ID разблокированных достижений
                ach = self.achievements_list[ach_id]# Получаем данные
                print(f"  {ach['name']} - {ach['desc']}")

        # Находим все заблокированные достижения
        locked_ids = [ach_id for ach_id in self.achievements_list if ach_id not in self.achievements["unlocked"]]
        if locked_ids:
            print(f"\nБлижайшие к разблокировке:")
            for ach_id in locked_ids:
                ach = self.achievements_list[ach_id]# Получаем данные
                progress = self.get_achievement_progress(ach_id)# Получаем текстовое представление прогресса
                if progress:
                    print(f"  {ach['name']} - {progress}")

    def get_achievement_progress(self, ach_id):
        """Возвращает прогресс заблокированного достижения по id"""
        stats = self.achievements["stats"]
        ach = self.achievements_list[ach_id]
        stat_key = ach["stat_key"]
        required = ach["required"]

        if ach_id == "all_games":
            all_game_types = ["blackjack", "slots", "roulette", "chests"]
            played = sum(1 for game in all_game_types if stats.get(f"{game}_games", 0) > 0) # Количество сыгранных игр
            return f"Игр освоено: {played}/4"

        current = stats.get(stat_key, 0)
        if "games" in stat_key:
            return f"{current}/{required} игр"
        elif "wins" in stat_key:
            return f"{current}/{required} побед"
        elif stat_key == "biggest_win":
            return f"Лучший выигрыш: {current}/{required}"
        elif stat_key == "highest_balance":
            return f"Баланс: {current}/{required}"
        elif stat_key == "comeback_wins":
            return f"{current}/{required} возвращений"

        return ""# Для неизвестных типов возвращаем пустую строку

achievements = SimpleAchievements()
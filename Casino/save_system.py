import json
import os
from datetime import datetime
from achievements import SimpleAchievements

class PlayerProfile:
    """Класс для представления профиля одного игрока"""

    def __init__(self, name, initial_balance):
        self.name = name
        self.balance = initial_balance
        self.created_at = datetime.now().isoformat()
        self.last_played = datetime.now().isoformat()

        self.achievements = SimpleAchievements()
        self.achievements.file = "achievements.json"
        self.load_player_achievements()

    def update_last_played(self):
        """Обновляет время последней игры"""
        self.last_played = datetime.now().isoformat()

    def load_player_achievements(self):
        """Загружает достижения конкретного игрока из общего файла"""
        if os.path.exists(self.achievements.file):
            with open(self.achievements.file, 'r') as f:
                all_data = json.load(f)
                if self.name.lower() in all_data:# Если есть данные для этого игрока, то загружаем
                    self.achievements.achievements = all_data[self.name.lower()]
                else:
                    self.achievements.achievements = self.achievements.create_new_data()
                    self.save_player_achievements()
        else:# Файл не существует - создаём новый
            self.achievements.achievements = self.achievements.create_new_data()
            self.save_player_achievements()

    def save_player_achievements(self):
        """Сохраняет достижения игрока в общий файл"""
        all_data = {}

        if os.path.exists(self.achievements.file):
            with open(self.achievements.file, 'r') as f:# Загружаем существующие данные
                all_data = json.load(f)

        all_data[self.name.lower()] = self.achievements.achievements # Обновляем

        with open(self.achievements.file, 'w') as f:
            json.dump(all_data, f)# Сохраняем обратно

    def to_dict(self):
        """Преобразует профиль в словарь для сохранения"""
        return {
            "name": self.name,
            "balance": self.balance,
            "created_at": self.created_at,
            "last_played": self.last_played
        }

    @staticmethod
    def from_dict(data):
        """Создаёт профиль из словаря"""
        profile = PlayerProfile(data["name"], data["balance"])
        profile.created_at = data["created_at"]
        profile.last_played = data["last_played"]
        return profile


class ProfileManager:
    """Класс для управления профилями всех игроков"""

    def __init__(self):
        self.filename = "player_profiles.json"
        self.profiles = {}
        self.current_profile = None
        self.load_profiles()

    def load_profiles(self):
        """Загружает все профили из файла"""
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                data = json.load(f)
                for profile_data in data:
                    profile = PlayerProfile.from_dict(profile_data)
                    self.profiles[profile.name.lower()] = profile

    def save_profiles(self):
        """Сохраняет все профили в файл"""
        with open(self.filename, 'w') as f:
            profiles_data = [p.to_dict() for p in self.profiles.values()]
            json.dump(profiles_data, f)

    def create_profile(self, name):
        """Создаёт новый профиль игрока"""
        name_lower = name.lower()
        if name_lower in self.profiles:
            print(f"Профиль '{name}' уже существует!")
            return self.profiles[name_lower]

        profile = PlayerProfile(name, 1000)
        self.profiles[name_lower] = profile
        self.save_profiles()
        print(f"Профиль '{name}' успешно создан!")
        return profile

    def get_profile(self, name):
        """Получает профиль по имени"""
        return self.profiles.get(name.lower())

    def delete_profile(self, name):
        """Удаляет профиль игрока"""
        name_lower = name.lower()
        if name_lower in self.profiles:
            achievements_file = "achievements.json"  # Удаляем достижения игрока из общего файла
            if os.path.exists(achievements_file):
                with open(achievements_file, 'r') as f:
                    all_data = json.load(f)

                if name_lower in all_data:
                    del all_data[name_lower]# Удаляем запись этого игрока

                with open(achievements_file, 'w') as f:
                    json.dump(all_data, f)# Сохраняем обратно

            del self.profiles[name_lower]
            self.save_profiles()
            print(f"Профиль '{name}' удалён")
            return True
        print(f"Профиль '{name}' не найден")
        return False

    def list_profiles(self):
        """Возвращает список всех профилей"""
        return self.profiles.values()

    def select_profile(self, name):
        """Выбирает текущий профиль для игры"""
        profile = self.get_profile(name)
        if profile:
            self.current_profile = profile
            print(f"Профиль '{name}' выбран. Баланс: {profile.balance}")
        else:
            print(f"Профиль '{name}' не найден")
        return profile

    def show_profile_info(self, name):
        """Показывает базовую информацию о профиле"""
        profile = self.get_profile(name)
        if not profile:
            print(f"Профиль '{name}' не найден")
            return

        print(f"Профиль игрока: {profile.name}")
        print(f"Текущий баланс: {profile.balance}")
        print(f"Создан: {profile.created_at[:10]}")
        print(f"Последняя игра: {profile.last_played[:10]}")


# Глобальный экземпляр
profile_manager = ProfileManager()
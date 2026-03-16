from money_system import MoneySystem
from games.chests import ChestsGame
from games.roll import Roulette
from games.slots import SlotsGame
from games.black_jack import BlackjackGame
from save_system import profile_manager

class GameApp:
    """Основной класс игрового приложения"""

    def __init__(self):
        self.current_profile = None
        self.wallet = None
        self.game_map = {
            '1': ('blackjack', BlackjackGame, "Блэкджек"),
            '2': ('chests', ChestsGame, "Сундучки"),
            '3': ('slots', SlotsGame, "Слоты"),
            '4': ('roulette', Roulette, "Рулетка")
        }

    def run(self):
        """Запуск приложения"""
        self.login()
        self.game_loop()

    def login(self):
        """Выбор или создание профиля"""
        while True:
            profiles = profile_manager.list_profiles()

            if profiles:
                print("\nСуществующие профили:")
                for i, p in enumerate(profiles, 1):
                    print(f"  {i}. {p.name} | {p.balance}")

            print("\n[N] — Создать новый профиль")
            choice = input("\nВведите имя для входа: ").strip()

            # Создание нового профиля
            if choice.upper() == 'N':
                name = input("Введите ваше имя: ").strip()
                if name and not profile_manager.get_profile(name):
                    self.current_profile = profile_manager.create_profile(name)
                    break
                elif profile_manager.get_profile(name):
                    print(f"Профиль '{name}' уже существует")
                    continue

            # Вход в существующий профиль
            profile = profile_manager.get_profile(choice)
            if profile:
                self.current_profile = profile
                print(f"\nДобро пожаловать, {profile.name}!")
                break

            # Предложение создать новый
            if input(f"Профиль '{choice}' не найден. Создать? (да/нет): ").lower() == 'да':
                self.current_profile = profile_manager.create_profile(choice)
                break

        self.wallet = MoneySystem(initial_balance=self.current_profile.balance)

    def game_loop(self):
        """Основной игровой цикл"""
        while True:
            print(f"\n{self.current_profile.name} | Баланс: {self.wallet.get_balance()}")
            print("1. Блэкджек\n2. Сундучки\n3. Слоты\n4. Рулетка\n5. Мой профиль\n0. Выход")

            choice = input("\nВыбор > ").strip()

            if choice == '0':
                self.exit()
                break
            elif choice in self.game_map:
                self.play_game(choice)
            elif choice == '5':
                if self.profile_menu() == "switch":
                    self.save_and_switch()
            else:
                print("Неверный выбор")

    def play_game(self, choice):
        """Запуск выбранной игры"""
        game_type, game_class, _ = self.game_map[choice]

        start_balance = self.wallet.balance
        game_class(self.wallet).start_game()
        end_balance = self.wallet.balance

        profit = end_balance - start_balance
        result = "win" if profit > 0 else "loss" if profit < 0 else "draw"

        # Записываем результат
        self.current_profile.achievements.record_game(
            game_type=game_type,
            result=result,
            start_balance=start_balance,
            end_balance=end_balance,
            bet=abs(profit) if profit < 0 else 0,
            jackpot=(game_type == "slots" and profit > 100)
        )

        # Сохраняем
        self.current_profile.balance = end_balance
        self.current_profile.update_last_played()
        self.current_profile.save_player_achievements()
        profile_manager.save_profiles()

        # Вывод результата
        if result == "win":
            print(f"Вы выиграли! Прибыль: +{profit}")
        elif result == "loss":
            print(f"Вы проиграли. Убыток: {profit}")
        else:
            print("Ничья!")

    def profile_menu(self):
        """Меню профиля"""
        while True:
            print(f"\nПрофиль: {self.current_profile.name}")
            print("1. Статистика и достижения\n2. Сменить профиль")
            print("3. Удалить профиль\n0. Назад")

            choice = input("\nВыбор > ").strip()

            if choice == '0':
                return None
            elif choice == '1':
                self.current_profile.achievements.show_stats()
                input("\nНажмите Enter...")
            elif choice == '2':
                return "switch"
            elif choice == '3':
                if input(f"Удалить '{self.current_profile.name}'? (да/нет): ").lower() == 'да':
                    profile_manager.delete_profile(self.current_profile.name)
                    return "switch"

    def save_and_switch(self):
        """Сохранение и смена профиля"""
        self.current_profile.balance = self.wallet.balance
        profile_manager.save_profiles()
        self.login()

    def exit(self):
        """Выход из приложения"""
        self.current_profile.balance = self.wallet.balance
        profile_manager.save_profiles()
        print(f"\nДо свидания, {self.current_profile.name}!")
        print(f"Ваш баланс сохранён: {self.current_profile.balance}")


if __name__ == "__main__":
    GameApp().run()
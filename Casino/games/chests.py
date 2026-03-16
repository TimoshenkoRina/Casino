import random
import time
from games.cards import Deck

main_ranks=['6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

def sort_cards(cards):
    """сортирует карты"""
    values = ['6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A'] # массив, в котором записана нужная сортировка

    def card_key(card):
        """проверяет, какого типа данные рассматриваются внутри функции. Либо множество, либо объект Card.
        Возвращает индекс, по которому потом будем сортировать данные"""
        if hasattr(card, 'rank'): # если у объекта есть атрибут rank - это объект класса Card
            return values.index(card.rank)
        else: # если нет, то это множество с такими же даннымиКак и в массиве values
            return values.index(card)

    return sorted(cards, key=card_key) # возвращаем отсортированный по индексам список

class Player:

    def __init__(self, name):
        self.name = name # имя игрока
        self.hand = [] # карты на руках
        self.chests = 0 # количество сундучков игрока

    def add_card(self, card):
        """добавляет карты на руки"""
        self.hand.extend(card) # добавляем карту
        self.check_chests() # проверяем, есть ли сундук

    def check_chests(self):
        """проверяет, собрался ли сундук"""
        for rank in main_ranks: # проходим по всем весам карт
            if sum(1 for c in self.hand if c.rank == rank)==4: # считаем единицы, если вес карты на руках совпадает
                self.chests += 1 # складываем сундук, если на руках 4 карты одинакового веса
                self.hand = [c for c in self.hand if c.rank != rank] # формируем заново карты на руках, без учета собравшегося сундучка
                print (f'\n==={self.name} собрал сундук из {rank}===')

    def remove_card(self, rank):
        """удаляет карты, если соперник их угадал"""
        give = [c for c in self.hand if c.rank == rank]
        self.hand = [c for c in self.hand if c.rank != rank] # формируем заново карты на руках, без учета отданных карт
        return give # возвращаем список карт, которые мы отдаем, если соперник правильно назвал масть

    def has_rank(self, rank):
        """проверяет, есть ли заданная карты на руках"""
        return any(c.rank == rank for c in self.hand) # возвращает True/False если есть хоть какая нибудь карты с нужным весом

class Computer(Player):

    def ask_rank(self):
        """спрашивает вес карты"""
        choice = random.choice(list(set(c.rank for c in self.hand))) # проверяем, какие карты есть на руках и выбираем из них рандомно один вес
        print (f'\nКомпьютер спросил карту {choice}')
        return choice

class Human(Player):

    def ask_rank(self):
        """спрашивает вес карты"""
        sorted_cards = sort_cards(self.hand)
        print (f'\nТвои карты: {sorted_cards}') # выводим карты игрока
        while True:
            rank = input(f'Спроси вес карты из предложенных: {sort_cards(set(c.rank for c in self.hand))}: ').upper().strip() # записываем, какой вес назвал пользователь и форматируем его
            if self.has_rank(rank): # если карта угадана, то возвращаем вес карты
                return rank
            print ('Можно спрашивать только те карты, которые есть на руках')

class ChestsGame:

    def __init__(self, money_sys):
        self.money_sys = money_sys # добавляем кошелек
        self.deck = Deck(size=36) # создаем колоду на 36 карт

        self.computer = Computer('Компьютер') # задаем компьютер
        self.human = Human('Пользователь') # задаем игрока

        self.first_player = self.human # задаем первого игрока как человека
        self.second_player = self.computer # задаем второго игрока как компьютер

    def switch_turn(self):
        """меняет местами пользователя и компьютера"""
        self.first_player, self.second_player = self.second_player, self.first_player

    def deal_cards(self):
        """раздает карты"""
        print ('Раздача карт...')
        time.sleep(1)
        for i in range (7):
            self.human.add_card([self.deck.draw()]) # добавляем карту пользователю
            self.computer.add_card([self.deck.draw()]) # добавляем карту компьютеру

    def play_turn(self):

        if not self.first_player.hand:  # если у игрока нет карт на руках, то игра заканчивается
            return False

        print (f'\nХодит {self.first_player.name}') # выводим, кто сейчас ходит (всегда первый игрок)
        time.sleep(1) # делаем паузу для красоты

        rank = self.first_player.ask_rank() # записываем вес карты
        if not self.second_player.has_rank(rank): # если такой карты у противника нет
            print (f'\nУ игрока {self.second_player.name} нет такой карты')
            new_card = self.deck.draw() # создаем новую карту
            self.first_player.add_card([new_card]) # добавляем игроку, который ходил, новую карту
            if self.first_player.name == 'Пользователь': # проверяем имя игрока
                print (f'Пользователь забирает карту "{new_card}"') # если это пользователь, то показываем, какую карту мы взяли
            self.switch_turn() # меняем игроков местами
            return True
        else:
            print (f'\nУ игрока {self.second_player.name} есть такая карта')
            won_cards = self.second_player.remove_card(rank) # записываем карты, которые игрок угадал, что бы их отдать
            self.first_player.add_card(won_cards) # записываем игроку выигранные карты
            print (f'{self.first_player.name} забирает карту "{won_cards}"')
            return True

    def start_game(self):
        print("\n==СУНДУЧКИ==")
        time.sleep(2)

        bet = self.money_sys.place_bet() # записываем ставку
        if bet==0: # если ставка 0, возвращаем игрока в основное меню
            return

        self.deal_cards() # раздаем карты

        while True:
            if self.human.check_chests()==4 or self.computer.check_chests()==4:
                break # если уже есть 4 сундучка. В таком случае игра заканчивается
            if len(self.computer.hand)==0 or len(self.human.hand)==0:
                break # если у кого-то закончились карты игра тоже заканчивается
            if not self.play_turn():
                break

        print ('Игра окончена, считаем сундучки...')
        time.sleep(2)

        print (f'Пользователь: {self.human.chests} \nКомпьютер: {self.computer.chests}')

        if self.human.chests>self.computer.chests:
            print (f'ПОБЕДА! \nВаш выигрыш: {bet*2}')
            self.money_sys.add_money(bet*2)
        else:
            print ('ПОРАЖЕНИЕ')
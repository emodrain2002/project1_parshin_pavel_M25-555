import math

from labyrinth_game.constants import ROOMS

_NUMBER_WORDS = {
    0: "ноль",
    1: "один",
    2: "два",
    3: "три",
    4: "четыре",
    5: "пять",
    6: "шесть",
    7: "семь",
    8: "восемь",
    9: "девять",
    10: "десять",
    11: "одиннадцать",
    12: "двенадцать",
    13: "тринадцать",
    14: "четырнадцать",
    15: "пятнадцать",
    16: "шестнадцать",
    17: "семнадцать",
    18: "восемнадцать",
    19: "девятнадцать",
    20: "двадцать",
    30: "тридцать",
    40: "сорок",
    50: "пятьдесят",
    60: "шестьдесят",
    70: "семьдесят",
    80: "восемьдесят",
    90: "девяносто",
    100: "сто",
}


def _int_to_ru_word(n: int) -> str | None:
    """Преобразует число в русское слово"""
    if n in _NUMBER_WORDS:
        return _NUMBER_WORDS[n]
    if 21 <= n <= 99:
        tens = (n // 10) * 10
        ones = n % 10
        if tens in _NUMBER_WORDS and ones in _NUMBER_WORDS:
            return f"{_NUMBER_WORDS[tens]} {_NUMBER_WORDS[ones]}"
    return None


def _normalize(s: str) -> str:
    """Приводит строку к нижнему регистру и убирает пробелы с краев"""
    return s.strip().lower()


def _answer_variants(answer: str) -> set:
    """Возвращает все варианты ответа: цифрой или словом по-русски"""
    ans = _normalize(answer)
    variants = {ans}

    try:
        n = int(ans)
        variants.add(str(n))
        ru = _int_to_ru_word(n)
        if ru:
            variants.add(ru)
    except ValueError:
        for k, v in _NUMBER_WORDS.items():
            if ans == v:
                variants.add(str(k))
                variants.add(v)
                break

    return variants


def get_input(prompt="> "):
    """Считывает ввод пользователя"""
    try:
        input_value = input(prompt)
        return input_value.strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def describe_current_room(game_state):
    """Показывает название комнаты, описание, предметы и выходы."""
    room_name = game_state["current_room"]
    room = ROOMS[room_name]

    print(f"== {room_name.upper()} ==")

    print(room["description"])

    if not room.get("puzzle") and room["items"]:
        print("Заметные предметы:")
        for item in room["items"]:
            print(f"- {item}")

    print("Выходы:")
    for direction, next_room in room["exits"].items():
        print(f"- {direction} -> {next_room}")

    if room["puzzle"]:
        print("Кажется, здесь есть загадка (используйте команду solve).")


def solve_puzzle(game_state):
    """Показывает загадку комнаты, проверяет ответ и выдаёт предметы."""
    current_room_name = game_state["current_room"]
    room = ROOMS[current_room_name]

    if not room.get("puzzle"):
        print("Загадок здесь нет.")
        return

    question, answer = room["puzzle"]

    print("Загадка:")
    print(question)

    user_answer = get_input("Ваш ответ: ")
    user_norm = _normalize(user_answer)

    valid_variants = _answer_variants(str(answer))

    if user_norm in valid_variants:
        print("Вы решили загадку!")

        if room.get("items"):
            for item in list(room["items"]):
                if item not in game_state["player_inventory"]:
                    game_state["player_inventory"].append(item)
                    print(f"Вы получили предмет: {item}")
            room["items"].clear()

        room["puzzle"] = None
    else:
        print("Неверно. Попробуйте снова.")
        if current_room_name == "trap_room":
            try:
                trigger_trap(game_state)
            except NameError:
                pass


def attempt_open_treasure(game_state):
    """Обрабатывает открытие сундука"""
    current_room_name = game_state["current_room"]
    room = ROOMS[current_room_name]

    if "treasure_chest" not in room.get("items", []):
        print("Здесь нет сундука для открытия.")
        return

    inventory = game_state["player_inventory"]

    if "treasure_key" in inventory:
        print("Вы применяете ключ, и замок щёлкает. Сундук открыт!")
        room["items"].remove("treasure_chest")
        print("В сундуке сокровище, вы победили!")
        game_state["game_over"] = True
        return

    answer = get_input("Сундук заперт. Хотите ввести код? (да/нет) ")
    if answer == "да":
        print(room.get("puzzle", (None, None))[0])
        user_code = get_input("Введите код: ")
        correct_code = room.get("puzzle", (None, None))[1]
        if user_code == correct_code:
            print("Код верный! Сундук открыт.")
            room["items"].remove("treasure_chest")
            print("В сундуке сокровище, вы победили!")
            game_state["game_over"] = True
        else:
            print("Неверный код. Сундук не открылся.")
    else:
        print("Вы отступаете от сундука.")


def show_help(COMMANDS):
    """Показывает список доступных команд"""
    print("\nДоступные команды:\n")
    for cmd, desc in COMMANDS.items():
        print(f"{cmd.ljust(16)} — {desc}")
    print()


def pseudo_random(seed: int, modulo: int) -> int:
    """Генерирует псевдослучайное число на основе синуса."""
    x = math.sin(seed * 12.9898) * 43758.5453

    fractional_part = x - math.floor(x)

    result = int(fractional_part * modulo)

    return result


def trigger_trap(game_state):
    """Обработка срабатывания ловушки"""
    print("Ловушка активирована! Пол стал дрожать...")

    inventory = game_state["player_inventory"]

    if inventory:
        modulo = len(inventory)
        seed = game_state["steps_taken"]

        random_index = pseudo_random(seed, modulo)
        lost_item = inventory.pop(random_index)

        print(f"Вы потеряли предмет: {lost_item}!")

    else:
        seed = game_state["steps_taken"]
        danger_value = pseudo_random(seed, 10)

        if danger_value < 3:
            print("Вы погибли. Игра окончена.")
            game_state["game_over"] = True
        else:
            print("Вы чудом выжили после ловушки, урон оказался не большим.")


def random_event(game_state):
    """Случайные события при движении"""
    seed = game_state["steps_taken"]
    room_name = game_state["current_room"]
    room = ROOMS[room_name]
    chance = pseudo_random(seed, 10)
    if chance != 0:
        return

    event_type = pseudo_random(seed + 1, 3)

    if event_type == 0:
        print("Вы нашли монетку")
        room["items"].append("coin")
        return

    if event_type == 1:
        print("Вы слышите странный шорох позади...")

        if "sword" in game_state["player_inventory"]:
            print("Вы испугали существо и оно убежало.")
        else:
            print("Фух, это просто скрипнула дверь.")
        return

    if event_type == 2:
        if room_name == "trap_room" and "torch" not in game_state["player_inventory"]:
            print("Комната становится опасной... Вам не хватает факела!")
            trigger_trap(game_state)
        else:
            print("Вы чувствуете странную дрожь, но всё успокаивается.")
        return

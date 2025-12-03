from labyrinth_game.constants import ROOMS
import math


def get_input(prompt="> "):
    try:
        input_value = input(prompt)
        return input_value.strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def describe_current_room(game_state):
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
    current_room_name = game_state["current_room"]
    room = ROOMS[current_room_name]

    if not room.get("puzzle"):
        print("Загадок здесь нет.")
        return

    question, answer = room["puzzle"]

    print("Загадка:")
    print(question)

    user_answer = get_input("Ваш ответ: ")

    if user_answer.lower() == answer.lower():
        print("Вы решили загадку!")

        if room["items"]:
            for item in room["items"]:
                if item not in game_state["player_inventory"]:
                    game_state["player_inventory"].append(item)
                    print(f"Вы получили предмет: {item}")
            room["items"].clear()

        room["puzzle"] = None
    else:
        print("Неверно. Попробуйте снова.")


def attempt_open_treasure(game_state):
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


def show_help():
    print("\nДоступные команды:")
    print("  go <direction>  - перейти в направлении (north/south/east/west)")
    print("  look            - осмотреть текущую комнату")
    print("  take <item>     - поднять предмет")
    print("  use <item>      - использовать предмет из инвентаря")
    print("  inventory       - показать инвентарь")
    print("  solve           - попытаться решить загадку в комнате")
    print("  quit            - выйти из игры")
    print("  help            - показать это сообщение")


def pseudo_random(seed: int, modulo: int) -> int:
    x = math.sin(seed * 12.9898) * 43758.5453

    fractional_part = x - math.floor(x)

    result = int(fractional_part * modulo)

    return result


def trigger_trap(game_state):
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


from labyrinth_game.utils import pseudo_random, trigger_trap
from labyrinth_game.constants import ROOMS


def random_event(game_state):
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

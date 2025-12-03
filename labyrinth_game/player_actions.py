from labyrinth_game.constants import ROOMS
from labyrinth_game.utils import describe_current_room, random_event


def show_inventory(game_state):
    """Показывает, что у игрока в инвентаре."""
    inventory = game_state.get("player_inventory", [])

    if not inventory:
        print("Инвентарь пуст.")
        return

    print("В вашем инвентаре:")
    for item in inventory:
        print(f"- {item}")


def move_player(game_state, direction):
    """Перемещает игрока в указанную комнату, проверяет ключ для treasure_room, \
        запускает события и описание комнаты."""
    current = game_state["current_room"]
    exits = ROOMS[current]["exits"]

    if direction not in exits:
        print("Нельзя пойти в этом направлении.")
        return

    new_room = exits[direction]

    if new_room == "treasure_room":
        if "rusty_key" in game_state["player_inventory"]:
            print(
                "Вы используете найденный ключ, чтобы открыть путь в комнату сокровищ."
            )
            game_state["current_room"] = new_room
        else:
            print("Дверь заперта. Нужен ключ, чтобы пройти дальше.")
            return
    else:
        game_state["current_room"] = new_room

    game_state["steps_taken"] += 1

    random_event(game_state)

    describe_current_room(game_state)


def take_item(game_state, item_name):
    """Позволяет игроку поднять предмет из комнаты и добавить его в инвентарь."""
    current = game_state["current_room"]
    room_items = ROOMS[current]["items"]

    if item_name not in room_items:
        print("Такого предмета здесь нет.")
        return

    game_state["player_inventory"].append(item_name)
    room_items.remove(item_name)

    print(f"Вы подняли: {item_name}")


def use_item(game_state, item_name):
    """Использует предмет из инвентаря и выводит результат действия."""
    inventory = game_state["player_inventory"]

    if item_name not in inventory:
        print("У вас нет такого предмета.")
        return

    match item_name:
        case "torch":
            print("Вы использовали факел. Стало посветлее.")

        case "sword":
            print("С мечом в руках вы стали гораздо сильнее.")

        case "bronze_box":
            print("Вы открыли бронзовую шкатулку.")
            if "rusty_key" not in inventory:
                inventory.append("rusty_key")
                print("Внутри лежит ржавый ключ.")
            else:
                print("Внутри ничего нет.")

        case _:
            print("Вы не знаете, как использовать этот предмет.")

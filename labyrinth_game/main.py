#!/usr/bin/env python3

from labyrinth_game.constants import COMMANDS
from labyrinth_game.player_actions import (
    move_player,
    show_inventory,
    take_item,
    use_item,
)
from labyrinth_game.utils import (
    attempt_open_treasure,
    describe_current_room,
    get_input,
    show_help,
    solve_puzzle,
)


def process_command(game_state, command: str):
    """Разбирает введённую команду игрока и вызывает нужную функцию игры."""
    parts = command.strip().split()
    if not parts:
        return

    cmd = parts[0].lower()
    arg = parts[1].lower() if len(parts) > 1 else None

    if cmd in ["north", "south", "east", "west"]:
        move_player(game_state, cmd)
        return

    match cmd:
        case "look":
            describe_current_room(game_state)
        case "inventory":
            show_inventory(game_state)
        case "go":
            if arg is None:
                print("Укажите направление: go north / go east / go west / go south.")
            else:
                move_player(game_state, arg)
        case "take":
            if arg is None:
                print("Укажите предмет: take torch / take key.")
            else:
                if arg == "treasure_chest":
                    print("Вы не можете поднять сундук, он слишком тяжелый.")
                else:
                    take_item(game_state, arg)
        case "use":
            use_item(game_state, arg)
        case "solve":
            if game_state["current_room"] == "treasure_room":
                attempt_open_treasure(game_state)
            else:
                solve_puzzle(game_state)
        case "exit" | "quit":
            print("Вы покинули лабиринт. Конец игры.")
            game_state["game_over"] = True
        case "help":
            show_help(COMMANDS)
        case _:
            print(
                'Неизвестная команда. Введите команду "help" для получения \
                    списка команд.'
            )


def main():
    """Создаёт начальное состояние и запускает игру."""
    game_state = {
        "player_inventory": [],
        "current_room": "entrance",
        "game_over": False,
        "steps_taken": 0,
    }

    print("Добро пожаловать в Лабиринт сокровищ!")
    describe_current_room(game_state)

    while not game_state["game_over"]:
        command = get_input("Введите команду: ")
        process_command(game_state, command)


if __name__ == "__main__":
    main()

from __future__ import annotations

from database import disconnect, verbinden
from environment import Environment, ExploreResult
from loader import choose_player_class, load_all
from print_style import slow_print
from room_data import forest

connection = verbinden()

every_data = load_all(connection)


disconnect(connection)

player_group = choose_player_class(every_data["classes"])
environment = Environment(
    forest, player_group, every_data["enemies_data"], every_data["registry"]
)
result = environment.exploring_menu()
if result == ExploreResult.GAME_OVER:
    slow_print("Game Over")
else:
    slow_print("You leave the forest")

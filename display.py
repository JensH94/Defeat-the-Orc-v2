from __future__ import annotations

from classes import Entity
from print_style import slow_print


def show_status(
    entity_group: list[Entity], title: str, show_resource: bool = True
) -> None:
    slow_print(f"-- {title} --")
    for entity in entity_group:
        slow_print(
            f"Name:{entity.name} | HP:{entity.current_health}/{entity.base_health}"
        )
        if show_resource:
            slow_print(
                f"Resource:{entity.current_resource}/{entity.max_resource}/"
                f"{entity.resource_type.capitalize()}"
            )
        for effect in entity._effects:
            slow_print(
                f"Effect:{effect.name} | Duration:{effect.effects_duration} rounds"
            )


def show_effect_tick(entity_name: str, amount: int, effect_name: str) -> None:
    if amount < 0:
        slow_print(f"{entity_name} takes {abs(amount)} damage from {effect_name}")
    else:
        slow_print(f"{entity_name} is healed for {amount} from {effect_name}")


def show_heal(target_name: str, amount: int) -> None:
    slow_print(f"{target_name} is healed for {amount}")

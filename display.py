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
        for effect in entity.entity_effects:
            slow_print(
                f"Effect:{effect.name} | Duration:{effect.effects_duration} rounds"
            )

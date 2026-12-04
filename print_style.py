from __future__ import annotations

import time


# Textanimation für Print
def slow_print(text: str, delay: float = 0.03) -> None:
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


# Textanimation für Input
def slow_input(text: str, delay: float = 0.03) -> str:
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    return input()

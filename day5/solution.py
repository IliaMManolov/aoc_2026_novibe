import re
from dataclasses import dataclass


class Token:
    def apply(self, state: int) -> int:
        raise NotImplementedError


@dataclass
class Number(Token):
    number: int

    def apply(self, state: int) -> int:
        return int(str(state) + str(self.number))


@dataclass
class Mult(Token):
    multiplier: int

    def apply(self, state: int) -> int:
        return state * self.multiplier


@dataclass
class Div(Token):
    divisor: int

    def apply(self, state: int) -> int:
        return state // self.divisor


@dataclass
class Replace(Token):
    from_number: int
    to_number: int

    def apply(self, state: int) -> int:
        return int(str(state).replace(str(self.from_number), str(self.to_number)))


@dataclass
class Oct(Token):
    def apply(self, state: int) -> int:
        return int(oct(state)[2:])


@dataclass
class Backspace(Token):
    def apply(self, state: int) -> int:
        return state // 10


def word_to_token(word: str) -> Token:
    word = word.strip().strip("[]")

    if word == "oct":
        return Oct()
    if word == "bksp":
        return Backspace()
    if "->" in word:
        a, b = word.split("->")
        return Replace(int(a), int(b))
    if word.startswith("*"):
        return Mult(int(word[1:]))
    if word.startswith("/"):
        return Div(int(word[1:]))
    return Number(int(word))


def line_to_tokens(line: str) -> list[Token]:
    return [word_to_token(word) for word in line.split(" ")]


def evaluate_statement(tokens: list[Token]) -> int:
    state = 0
    for token in tokens:
        state = token.apply(state)
    return state


def reach(
    buttons: list[Token], presses: int | None = None, limit: int | None = None
) -> set[int]:
    seen: set[int] = {0}
    current: set[int] = {0}
    step = 0
    while current and (presses is None or step < presses):
        nxts = {b.apply(s) for s in current for b in buttons}
        if limit is not None:
            nxts = {n for n in nxts if n <= limit}
        current = nxts - seen
        seen |= current
        step += 1
    return seen


def solve_p1(line: str) -> int:
    return sum(reach(line_to_tokens(line), 3))


def solve_p2(line: str) -> int:
    return sum(reach(line_to_tokens(line), None, limit=10_000))


input_filename = "input.txt"

with open(input_filename) as f:
    line = f.readline()

    p1_answer = solve_p1(line)

    p2_answer = solve_p2(line)

print(p1_answer)
print(p2_answer)

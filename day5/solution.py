from dataclasses import dataclass
import re

class Token:
    pass

@dataclass
class Number(Token):
    number: int

@dataclass
class Mult(Token):
    multiplier: int

@dataclass
class Div(Token):
    divisor: int

@dataclass
class Replace(Token):
    from_number: int
    to_number: int

@dataclass
class Oct(Token):
    pass

@dataclass
class Backspace(Token):
    pass

def word_to_token(word: str) -> Token:
    if 'oct' in word:
        return Oct()
    if 'bksp' in word:
        return Backspace()

    m = re.search(r'(?P<a>\d+)\s*->\s*(?P<b>\d+)', word)
    if m:
        a, b = int(m.group('a')), int(m.group('b'))
        return Replace(a, b)

    m = re.search(r'\s*/\s*(?P<a>\d+)', word)
    if m:
        a = int(m.group('a'))
        return Div(a)

    m = re.search(r'\s*\*\s*(?P<a>\d+)', word)
    if m:
        a = int(m.group('a'))
        return Mult(a)

    m = re.search(r'(?P<a>\d+)', word)
    if m:
        a = int(m.group('a'))
        return Number(a)

    print(word)

    assert False, "Bad input!"


def line_to_tokens(line: str) -> list[Token]:
    return [word_to_token(word) for word in line.split(' ')]

def evaluate_token(state: int, token: Token) -> int:
    if isinstance(token, Number):
        state = state * 10**len(str(token.number)) + token.number
    if isinstance(token, Mult):
        state = state * token.multiplier
    if isinstance(token, Div):
        state = state // token.divisor
    if isinstance(token, Replace):
        state = int(
            re.sub(
                str(token.from_number),
                str(token.to_number),
                str(state)
            )
        )
    if isinstance(token, Oct):
        state = int(oct(state)[2:]) # Skip the 0o at the start
    if isinstance(token, Backspace):
        state = state // 10

    return state

def evauluate_statement(tokens: list[Token]) -> int:
    state = 0
    for token in tokens:
        state = evaluate_token(state, token)
    return state

def solve_p1(line: str) -> int:
    buttons = line_to_tokens(line)
    possible_results = set()
    possible_results.add(0)

    for button1 in buttons:
        possible_results.add(evauluate_statement([button1]))

    for button1 in buttons:
        for button2 in buttons:
            possible_results.add(evauluate_statement([button1, button2]))

    for button1 in buttons:
        for button2 in buttons:
            for button3 in buttons:
                possible_results.add(evauluate_statement([button1, button2, button3]))


    print(possible_results)

    return sum(possible_results)

def solve_p2(line: str) -> int:
    buttons = line_to_tokens(line)
    reachable = set()
    reachable.add(0)

    unprocessed = [0]

    while len(unprocessed) > 0:
        top = unprocessed.pop()

        for button in buttons:
            new_result = evaluate_token(top, button)
            if new_result >= 10000:
                continue
            if new_result in reachable:
                continue
            reachable.add(new_result)
            unprocessed.append(new_result)

    return sum(reachable)


input_filename = 'input.txt'

with open(input_filename) as f:
    line = f.readline()

    p1_answer = solve_p1(line)

    p2_answer = solve_p2(line)

print(p1_answer)
print(p2_answer)

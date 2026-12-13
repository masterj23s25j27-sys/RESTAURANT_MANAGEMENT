from dataclasses import dataclass

from django.core.exceptions import ValidationError


@dataclass(frozen=True)
class Rules:
    name: str
    description: str
    width: int
    height: int
    streak: int = 0
    gravity: bool = False

    def initial_board(self):
        return [0] * (self.width * self.height) if self.streak else [3, 5, 7]


GAMES = {
    "tic-tac-toe": Rules("Tic-Tac-Toe", "Line up three marks on a 3 × 3 board.", 3, 3, 3),
    "four-in-a-row": Rules("Four in a Row", "Drop a piece into a column and connect four.", 7, 6, 4, True),
    "five-in-a-row": Rules("Five in a Row", "Place stones and build a line of five.", 9, 9, 5),
    "last-counter": Rules("Last Counter", "Take any number from one pile. Taking the last counter wins.", 3, 1),
}


def has_line(board, rules, position, player):
    row, column = divmod(position, rules.width)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        count = 1
        for direction in (-1, 1):
            y, x = row + dy * direction, column + dx * direction
            while 0 <= y < rules.height and 0 <= x < rules.width and board[y * rules.width + x] == player:
                count += 1
                y += dy * direction
                x += dx * direction
        if count >= rules.streak:
            return True
    return False


def play(rules, board, player, position, count):
    board = board.copy()
    if not rules.streak:
        if not 0 <= position < len(board) or not 1 <= count <= board[position]:
            raise ValidationError("Choose a pile and an available number of counters.")
        board[position] -= count
        return board, player if not any(board) else 0

    if rules.gravity:
        if not 0 <= position < rules.width:
            raise ValidationError("Choose a column.")
        position = next((row * rules.width + position for row in range(rules.height - 1, -1, -1)
                         if not board[row * rules.width + position]), -1)
    if not 0 <= position < len(board) or board[position]:
        raise ValidationError("Choose an open space.")
    board[position] = player
    if has_line(board, rules, position, player):
        return board, player
    return board, 3 if all(board) else 0


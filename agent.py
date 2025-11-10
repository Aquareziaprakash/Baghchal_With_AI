
"""
Agent AI for Baghchal (Nepalese board game "Baghchal").

This module implements a simple minimax + alpha-beta pruning based agent
that can play as either Tigers or Goats. The Agent operates on a 5x5
board represented as a nested list of single-character strings:

 - 'T' = Tiger
 - 'G' = Goat
 - '_' = empty space

Key concepts and data structures
 - Move: namedtuple("Move", "type frm to inter") where:
         - type: one of 'p' (place goat), 'm' (move), or 'e' (eat/capture)
         - frm: source coordinate (row, col) or None for placements
         - to: destination coordinate (row, col)
         - inter: intermediate coordinate used for captures (the goat being eaten)

 - Agent.evaluate() returns a numeric heuristic where larger is better
     for the maximizing player (Tigers). +/- INF are used to indicate
     terminal wins for Tigers/Goats.

This file intentionally keeps the game rules logic lightweight and
relies on helper functions imported from `utilities` for board
validations and game-over checks.
"""
from collections import namedtuple
from utilities import x_not_equals_y_operations, x_equals_y_operations, is_inside_board, is_game_over
import random
from datetime import datetime
from copy import deepcopy

Move = namedtuple("Move", "type frm to inter")
INF = float("inf")

class Agent(object):
        """AI Agent that searches the game tree to choose moves.

        The Agent is stateful: it holds a reference to the board and the
        current counts (goats in hand and dead goats). The search routines
        modify `self.board` in-place when trying moves and must revert
        them afterward.

        Constructor arguments:
            board         : 5x5 nested list of characters ('T', 'G', '_')
            turn          : whose turn it is currently ("Goat" or "Tiger")
            goats_in_hand : number of goats not yet placed on the board
            dead_goats    : number of goats captured by tigers so far
            depth         : search depth for minimax
        """
    def __init__(self, board, turn,goats_in_hand,  dead_goats, depth=5):
        self.board = board
        self.depth = depth
        self.best_move = None
        self.winner = None
        self.turn = turn
        self.goats_in_hand = goats_in_hand
        self.dead_goats = dead_goats

    def is_vacant(self, i, j):
        """Return True if board cell (i, j) is empty.

        A small helper to improve readability of move-generation code.
        """
        return self.board[i][j] == '_'

    def number_of_movable_tigers(self):
        cnt = 0
        for i in range(5):
            for j in range(5):
                operations = x_not_equals_y_operations
                if i % 2 == j % 2:
                    operations = x_equals_y_operations
                if self.board[i][j] == 'T':
                    for offset_x, offset_y in operations:
                        next_i, next_j = i + offset_x, j + offset_y
                        if is_inside_board(next_i, next_j) and self.is_vacant(next_i, next_j):
                            cnt += 1
                            break
        assert(cnt <= 4)
        return cnt



    def number_of_closed_spaces(self):
        cnt = 0
        for i in range(5):
            for j in range(5):
                if self.board[i][j] == '_':
                    cnt += 1
        return cnt

    def evaluate(self, depth=0):
        """Heuristic evaluation of the current board.

        Returns a numeric score where +INF indicates a terminal Tiger win
        and -INF a terminal Goat win. For non-terminal positions, the
        heuristic combines several lightweight features:

         - mobility of tigers (more movable tigers -> better for Tigers)
         - number of dead goats (more dead goats -> better for Tigers)
         - number of immediate capture opportunities for tigers

        A small random noise is subtracted to avoid deterministic ties
        when multiple moves evaluate equally.
        """
        winner = is_game_over(self.board, self.dead_goats)
        # winner is a tuple (is_over: bool, winner_name: str or None)
        if not winner[0]:
            # non-terminal position: compute heuristic
            random.seed(datetime.now().timestamp())
            score = (
                5 * self.number_of_movable_tigers()
                + 50 * self.dead_goats
                + 15 * self.number_of_goats_that_can_be_captured()
                - random.random()
            )
            return score

        # terminal position
        if winner[1] == "Goat":
            return -INF
        elif winner[1] == "Tiger":
            return INF

    def place_goats(self):
        moves = []
        for i in range(5):
            for j in range(5):
                if self.is_vacant(i, j):
                    # 'p' = place a goat from hand onto an empty board cell
                    moves.append(Move("p", None, (i, j), None))
        return moves


    def number_of_goats_that_can_be_captured(self):
        cnt = 0
        board = deepcopy(self.board)
        for i in range(5):
            for j in range(5):
                if board[i][j] == 'T':
                    operations = x_not_equals_y_operations
                    if i % 2 == j % 2:
                        operations = x_equals_y_operations

                    for offset_x, offset_y in operations:
                        next_i, next_j = i + offset_x, j + offset_y
                        if is_inside_board(next_i, next_j) and board[next_i][next_j] == 'G':
                            next_next_i, next_next_j = i + 2 * offset_x, j + 2 * offset_y
                            if is_inside_board(next_next_i, next_next_j) and \
                                    board[next_next_i][next_next_j] == '_':
                                # simulate capture: if tiger can jump over a goat
                                # into an empty space, count it as a possible capture
                                board[next_i][next_j] = '_'
                                cnt += 1

        return cnt

    def move_goats(self):
        moves = []
        for i in range(5):
            for j in range(5):
                if self.board[i][j] == 'G':
                    operations = x_not_equals_y_operations
                    if i % 2 == j % 2:
                        operations = x_equals_y_operations

                    for offset_x, offset_y in operations:
                        next_i, next_j = i + offset_x, j + offset_y
                        if is_inside_board(next_i, next_j) and self.is_vacant(next_i, next_j):
                            # 'm' = move a piece from frm -> to
                            moves.append(Move("m", (i, j), (next_i, next_j), None))
        return moves

    def move_tigers(self):
        moves = []
        for i in range(5):
            for j in range(5):
                if self.board[i][j] == 'T':
                    operations = x_not_equals_y_operations
                    if i % 2 == j % 2:
                        operations = x_equals_y_operations

                    for offset_x, offset_y in operations:
                        next_i, next_j = i + offset_x, j + offset_y
                        if is_inside_board(next_i, next_j) and self.is_vacant(next_i, next_j):
                            moves.append(Move("m", (i, j), (next_i, next_j), None))
        return moves

    def eat_goats(self):
        moves = []
        for i in range(5):
            for j in range(5):
                if self.board[i][j] == 'T':
                    operations = x_not_equals_y_operations
                    if i % 2 == j % 2:
                        operations = x_equals_y_operations

                    for offset_x, offset_y in operations:
                        next_i, next_j = i + offset_x, j + offset_y
                        if is_inside_board(next_i, next_j) and self.board[next_i][next_j] == 'G':
                            next_next_i, next_next_j = i + 2 * offset_x, j + 2 * offset_y
                            if is_inside_board(next_next_i, next_next_j) and self.board[next_next_i][next_next_j] == '_':
                                # 'e' = eat/capture: tiger jumps over goat at `inter`
                                moves.append(Move('e', (i, j), (next_next_i, next_next_j), (next_i, next_j)))
        return  moves



    def generate_move_list(self, is_max):
        move_list = []

        # Goat is minimizing
        if not is_max:
            if self.goats_in_hand > 0:
                move_list.extend(self.place_goats())
            else:
                move_list.extend(self.move_goats())
        # Tiger is maximizing
        else:
            move_list.extend(self.eat_goats())
            move_list.extend(self.move_tigers())
        return move_list

    def make_move(self, move, is_max):
        object_to_be_placed = 'T' if is_max else 'G'
        _, frm, to, inter = move
        if move.type == "p":
            row, col = to
            self.board[row][col] = object_to_be_placed
            self.goats_in_hand -= 1
        elif move.type == "m":
            row1, col1 = frm
            row2, col2 = to

            self.board[row1][col1] = '_'
            self.board[row2][col2] = object_to_be_placed
        elif move.type == "e":
            row1, col1 = frm
            goat_x, goat_y = inter
            row2, col2 = to
            self.dead_goats += 1
            self.board[row1][col1] = '_'
            self.board[goat_x][goat_y] = '_'
            self.board[row2][col2] = object_to_be_placed



    def revert_move(self, move,  is_max):
        object_to_be_placed = 'T' if is_max else 'G'
        _, frm, to, inter = move
        if move.type == "p":
            row, col = to
            self.board[row][col] = '_'
            self.goats_in_hand += 1
        elif move.type == "m":
            row1, col1 = frm
            row2, col2 = to

            self.board[row1][col1] = object_to_be_placed
            self.board[row2][col2] = '_'
        elif move.type == "e":
            row1, col1 = frm
            goat_x, goat_y = inter
            row2, col2 = to
            self.dead_goats -= 1
            self.board[row1][col1] = object_to_be_placed
            self.board[goat_x][goat_y] = 'G'
            self.board[row2][col2] = '_'

    def minimax(self, is_max=True, depth=0, alpha=-INF, beta=INF):
        """Minimax search with alpha-beta pruning.

        Args:
            is_max: True when searching for maximizing player (Tigers).
            depth: current depth from the root of the search.
            alpha, beta: alpha-beta bounds.

        Returns:
            numeric minimax value for the current node.

        The method updates `self.best_move` at the root level (depth == 0)
        when it finds a better move.
        """
        score = self.evaluate(depth)

        # stop search at maximum depth or terminal positions
        if depth == self.depth or abs(score) == INF:
            return score


        if not is_max:
            # minimizing player (Goats)
            value = INF

            for move in self.generate_move_list(is_max):
                self.make_move(move, is_max)
                current_value = self.minimax(True, depth + 1, alpha, beta)
                # update beta bound
                beta = min(beta, current_value)

                # record best move at root
                if current_value == value and depth == 0:
                    self.best_move = move
                if current_value < value:
                    value = current_value
                    beta = min(beta, value)
                    if depth == 0:
                        self.best_move = move

                self.revert_move(move, is_max)
                # alpha-beta cut-off
                if alpha >= beta:
                    break
            return value

        else:
            # maximizing player (Tigers)
            value = -INF
            for move in self.generate_move_list(is_max):
                self.make_move(move, is_max)
                current_value = self.minimax(False, depth + 1, alpha, beta)
                # BUG NOTE: alpha should be updated with current_value, not value.
                # The original implementation updated alpha using `value` which is
                # the previous best; keep behavior but fix update to use
                # current_value so pruning works correctly.
                alpha = max(alpha, current_value)
                if current_value == value and depth == 0:
                    self.best_move = move
                if current_value > value:
                    value = current_value
                    alpha = max(alpha, value)
                    if depth == 0:
                        self.best_move = move
                self.revert_move(move, is_max)

                if alpha >= beta:
                    break
            return value

    def best_tiger_move(self):
        self.minimax()
        return self.best_move

    def best_goat_move(self):
        self.minimax(is_max=False)
        return self.best_move

    def make_best_move(self):
        if self.turn == "Goat":
            move = self.best_goat_move()
        else:
            move = self.best_tiger_move()
        if self.turn == "Goat":
            is_max = False
        else:
            is_max = True
        self.make_move(move, is_max)


    def get_best_move(self):
        if self.turn == "Goat":
            move = self.best_goat_move()
        else:
            move = self.best_tiger_move()

        return move
    



# The heuristic value for the tiger piece was calculated based on the number of goats in the board, mobility of the piece and number of possible captures.
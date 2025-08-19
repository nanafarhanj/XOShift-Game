import math
import random
from typing import List, Optional, Tuple

from agent_utils import get_all_valid_moves

score_3 = 100
score_4 = 1000
win_score = 10_000


def agent_move(board: List[List[Optional[str]]], player_symbol: str) -> Tuple[int, int, int, int]:
    valid_moves = get_all_valid_moves(board, player_symbol)

    if not valid_moves:
        return 0, 0, 0, 0

    size = len(board)
    depth = 8 - size

    global win_score
    if size == 3:
        win_score = score_3
    elif size == 4:
        win_score = score_4

    best_move = None

    try:
        for current_depth in range(1, depth + 1):
            _, move = minimax(board, current_depth, player_symbol, -math.inf, math.inf, True)
            if move:
                best_move = move
        if not best_move:
            best_move = valid_moves[0]
    except Exception as e:
        print("Error in minimax:", e)
        best_move = valid_moves[0]

    return best_move if best_move else random.choice(valid_moves)


def center_distance(move, size):
    # Manhattan distance from the board center
    _, _, tr, tc = move
    center = (size - 1) / 2
    return abs(tr - center) + abs(tc - center)


def minimax(board, depth, player_symbol, alpha, beta, is_maximizing):
    opponent_symbol = 'O' if player_symbol == 'X' else 'X'
    current_symbol = player_symbol if is_maximizing else opponent_symbol

    if depth == 0 or check_win(board, player_symbol) or check_win(board, opponent_symbol):
        return evaluate_board(board, player_symbol), None

    valid_moves = get_all_valid_moves(board, current_symbol)
    if not valid_moves:
        return evaluate_board(board, player_symbol), None

    scored_moves = []
    for move in valid_moves:
        new_board = apply_move_to_board(board, move, current_symbol)
        score = evaluate_board(new_board, player_symbol)
        scored_moves.append((score, move))

    size = len(board)
    scored_moves.sort(
        key=lambda x: (x[0], -center_distance(x[1], size)),
        reverse=is_maximizing
    )
    ordered_moves = [m for _, m in scored_moves]

    if is_maximizing:
        maxEval = -float('inf')
        best_move = None
        for move in ordered_moves:
            new_board = apply_move_to_board(board, move, current_symbol)
            eval, _ = minimax(new_board, depth - 1, player_symbol, alpha, beta, False)
            if eval > maxEval:
                maxEval = eval
                best_move = move
            alpha = max(alpha, eval)
            if beta <= alpha:
                break
        return maxEval, best_move
    else:
        minEval = float('inf')
        best_move = None
        for move in ordered_moves:
            new_board = apply_move_to_board(board, move, current_symbol)
            eval, _ = minimax(new_board, depth - 1, player_symbol, alpha, beta, True)
            if eval < minEval:
                minEval = eval
                best_move = move
            beta = min(beta, eval)
            if beta <= alpha:
                break
        return minEval, best_move


def evaluate_line(line, player_symbol, opponent_symbol):
    player_count = line.count(player_symbol)
    opponent_count = line.count(opponent_symbol)

    size = len(line)

    if player_count == size:
        return +win_score
    if opponent_count == size:
        return -win_score
    score = 0
    if player_count >= 2:
        score += 10 ** (player_count - 1)
    if opponent_count >= 2:
        score -= 10 ** (opponent_count - 1)

    if player_count > opponent_count:
        score += 10 * (player_count - 1)
    if opponent_count > player_count:
        score -= 10 * (opponent_count - 1)

    return score


def evaluate_board(board, player_symbol):
    opponent_symbol = 'O' if player_symbol == 'X' else 'X'
    if check_win(board, player_symbol):
        return +win_score
    if check_win(board, opponent_symbol):
        return -win_score
    size = len(board)
    score = 0
    for i in range(size):
        row = board[i]
        col = [board[j][i] for j in range(size)]
        score += evaluate_line(row, player_symbol, opponent_symbol)
        score += evaluate_line(col, player_symbol, opponent_symbol)

    main_diag = [board[i][i] for i in range(size)]
    anti_diag = [board[i][size - 1 - i] for i in range(size)]
    score += evaluate_line(main_diag, player_symbol, opponent_symbol)
    score += evaluate_line(anti_diag, player_symbol, opponent_symbol)

    return score


def check_win(board, symbol):
    size = len(board)
    # check rows
    for row in range(size):
        if all(board[row][col] == symbol for col in range(size)):
            return True
    # check columns
    for col in range(size):
        if all(board[row][col] == symbol for row in range(size)):
            return True
    # check main diagonal
    if all(board[i][i] == symbol for i in range(size)):
        return True
    # check anti-diagonal
    if all(board[i][size - 1 - i] == symbol for i in range(size)):
        return True

    return False


def apply_move_to_board(board, move, player_symbol):
    new_board = [row.copy() for row in board]
    sr, sc, tr, tc = move

    if sr == tr:
        if tc < sc:
            for col in range(sc, tc, -1):
                new_board[sr][col] = new_board[sr][col - 1]
        else:
            for col in range(sc, tc):
                new_board[sr][col] = new_board[sr][col + 1]
    else:
        if tr < sr:
            for row in range(sr, tr, -1):
                new_board[row][sc] = new_board[row - 1][sc]
        else:
            for row in range(sr, tr):
                new_board[row][sc] = new_board[row + 1][sc]

    new_board[tr][tc] = player_symbol
    return new_board

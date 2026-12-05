#!/usr/bin/env python3
"""
Tiny Checkers Engine - Readable Development Version
English Draughts (8x8) with negamax, alpha-beta, iterative deepening
Target: <= 4096 bytes when minified to main.py
"""

import json
import os
import sys
import urllib.request
import urllib.error

ENV_URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL not set")
SEED = int(os.environ.get("MAKEFUN_TRIAL_SEED", "0"))

# Deterministic RNG for tie-breaking
def rng():
    global SEED
    SEED = (SEED * 1103515245 + 12345) & 0x7fffffff
    return SEED

# Board: 32 dark squares, indexed 0-31 rank by rank from Black's side
# Rank 1: a1 c1 e1 g1 (0-3), Rank 2: b2 d2 f2 h2 (4-7), ..., Rank 8: b8 d8 f8 h8 (28-31)
# Precomputed neighbors: for each square, [NW, NE, SW, SE] indices or -1
N = [
    [-1, -1,  4,  5], [-1, -1,  5,  6], [-1, -1,  6,  7], [-1, -1,  7, -1],  # rank 1
    [ 0,  1,  8,  9], [ 1,  2,  9, 10], [ 2,  3, 10, 11], [ 3, -1, 11, -1],  # rank 2
    [ 4,  5, 12, 13], [ 5,  6, 13, 14], [ 6,  7, 14, 15], [ 7, -1, 15, -1],  # rank 3
    [ 8,  9, 16, 17], [ 9, 10, 17, 18], [10, 11, 18, 19], [11, -1, 19, -1],  # rank 4
    [12, 13, 20, 21], [13, 14, 21, 22], [14, 15, 22, 23], [15, -1, 23, -1],  # rank 5
    [16, 17, 24, 25], [17, 18, 25, 26], [18, 19, 26, 27], [19, -1, 27, -1],  # rank 6
    [20, 21, 28, 29], [21, 22, 29, 30], [22, 23, 30, 31], [23, -1, 31, -1],  # rank 7
    [24, 25, -1, -1], [25, 26, -1, -1], [26, 27, -1, -1], [27, -1, -1, -1],  # rank 8
]

# Direction vectors for men: Black moves "forward" = SW,SE (indices 2,3); White = NW,NE (0,1)
# For kings, all 4 directions

FILES = "abcdefgh"
RANKS = "12345678"

def sq_name(i):
    """Convert square index 0-31 to algebraic notation (e.g., a1, c3)"""
    rank = i // 4
    file = (i % 4) * 2 + rank % 2
    return FILES[file] + RANKS[rank]

def parse_pos(pos_str):
    """Parse position string into board array, side to move, no_capture_plies"""
    parts = pos_str.split()
    board_str = parts[0]
    side = parts[1]  # 'b' or 'w'
    ncp = int(parts[2]) if len(parts) > 2 else 0
    board = list(board_str)
    return board, side, ncp

def gen_moves(board, side):
    """Generate all legal moves for side. Returns list of (move_str, captures_list).
    Captures are mandatory; if any capture exists, only captures returned.
    Move string: squares piece stands on in turn, e.g., 'c3d4' or 'a3c5e7'.
    """
    my_man = 'b' if side == 'b' else 'w'
    my_king = 'B' if side == 'b' else 'W'
    opp_man = 'w' if side == 'b' else 'b'
    opp_king = 'W' if side == 'b' else 'B'
    opp = opp_man + opp_king
    fwd_dirs = (2, 3) if side == 'b' else (0, 1)  # SW,SE for Black; NW,NE for White

    captures = []
    steps = []

    # First pass: find all captures
    for i, pc in enumerate(board):
        if pc == my_man:
            # Man captures: jump 2 squares in forward directions
            for d in fwd_dirs:
                mid = N[i][d]
                if mid != -1 and board[mid] in opp:
                    land = N[mid][d]
                    if land != -1 and board[land] == '.':
                        captures.append((i, mid, land, d))
        elif pc == my_king:
            # King captures: jump 2 squares in any direction
            for d in range(4):
                mid = N[i][d]
                if mid != -1 and board[mid] in opp:
                    land = N[mid][d]
                    if land != -1 and board[land] == '.':
                        captures.append((i, mid, land, d))

    if captures:
        # Expand multi-captures recursively
        def expand_captures(board, start, path, captured):
            moves = []
            pc = board[start]
            is_king = pc in 'BW'
            dirs = range(4) if is_king else fwd_dirs
            found = False
            for d in dirs:
                mid = N[path[-1]][d]
                if mid != -1 and board[mid] in opp and mid not in captured:
                    land = N[mid][d]
                    if land != -1 and board[land] == '.':
                        found = True
                        # Make capture
                        new_board = board[:]
                        new_board[path[-1]] = '.'
                        new_board[mid] = '.'
                        promotes = False
                        if pc == my_man and ((side == 'b' and land >= 28) or (side == 'w' and land <= 3)):
                            new_board[land] = my_king
                            promotes = True
                        else:
                            new_board[land] = pc
                        # Crowning ends move even if more captures possible
                        if promotes:
                            moves.append((path + [land], captured + [mid]))
                        else:
                            moves.extend(expand_captures(new_board, start, path + [land], captured + [mid]))
            if not found:
                moves.append((path, captured))
            return moves

        all_cap_moves = []
        for start, mid, land, d in captures:
            new_board = board[:]
            new_board[start] = '.'
            new_board[mid] = '.'
            pc = board[start]
            promotes = False
            if pc == my_man and ((side == 'b' and land >= 28) or (side == 'w' and land <= 3)):
                new_board[land] = my_king
                promotes = True
            else:
                new_board[land] = pc
            if promotes:
                all_cap_moves.append(([start, land], [mid]))
            else:
                all_cap_moves.extend(expand_captures(new_board, start, [start, land], [mid]))

        # Convert to move strings
        for path, caps in all_cap_moves:
            move_str = ''.join(sq_name(s) for s in path)
            captures.append((move_str, len(caps)))

        # Sort by number of captures (most first), then random for determinism
        captures.sort(key=lambda x: (-x[1], rng()))
        return [m for m, _ in captures]

    # No captures: generate simple steps
    for i, pc in enumerate(board):
        if pc == my_man:
            for d in fwd_dirs:
                to = N[i][d]
                if to != -1 and board[to] == '.':
                    steps.append((i, to))
        elif pc == my_king:
            for d in range(4):
                to = N[i][d]
                if to != -1 and board[to] == '.':
                    steps.append((i, to))

    # Convert steps to move strings
    step_moves = [''.join(sq_name(s) for s in (fr, to)) for fr, to in steps]
    # Tie-break: prefer crowning, then man moves, then random
    def step_key(m):
        fr = int(m[1]) - 1  # from square rank
        to_rank = int(m[3]) - 1
        pc = board[[sq_name(i) for i in range(32)].index(m[:2])]
        crowns = (pc == my_man and ((side == 'b' and to_rank == 7) or (side == 'w' and to_rank == 0)))
        is_king = pc in 'BW'
        return (not crowns, is_king, rng())
    step_moves.sort(key=step_key)
    return step_moves

def make_move(board, move_str, side):
    """Apply move to board, return new board. Does not switch side."""
    path = [move_str[i:i+2] for i in range(0, len(move_str), 2)]
    idxs = [[sq_name(i) for i in range(32)].index(s) for s in path]
    new_board = board[:]
    pc = new_board[idxs[0]]
    new_board[idxs[0]] = '.'
    my_king = 'B' if side == 'b' else 'W'
    is_capture = len(idxs) > 2 or abs(idxs[1] - idxs[0]) > 4  # heuristic: jump lands 2 squares away

    for j in range(1, len(idxs)):
        if is_capture and j % 2 == 1:
            # Jumped piece - remove it
            mid_idx = (idxs[j-1] + idxs[j]) // 2  # This works for adjacent diagonal indices? No, need proper mid.
            # Actually need to find the mid square properly
            pass
        if j == len(idxs) - 1:
            # Last square: check promotion
            to_rank = idxs[j] // 4
            if pc in 'bw' and ((side == 'b' and to_rank == 7) or (side == 'w' and to_rank == 0)):
                new_board[idxs[j]] = my_king
            else:
                new_board[idxs[j]] = pc
    return new_board

# ---- Simpler move application for search ----
# We'll do board manipulation inline in search for speed and size

def eval_board(board, side):
    """Static evaluation from side's perspective. Positive = good for side."""
    my_man = 'b' if side == 'b' else 'w'
    my_king = 'B' if side == 'b' else 'W'
    opp_man = 'w' if side == 'b' else 'b'
    opp_king = 'W' if side == 'b' else 'B'

    score = 0
    # Material: man=100, king=150 (slightly more than 1.5x man)
    # Advancement: men on back rank (safe) +5, men near promotion +10
    # Mobility: count moves
    # King safety / center control

    for i, pc in enumerate(board):
        if pc == my_man:
            score += 100
            rank = i // 4
            if side == 'b':
                if rank == 0: score += 5  # back rank guard
                elif rank >= 5: score += 10  # advanced
            else:
                if rank == 7: score += 5
                elif rank <= 2: score += 10
        elif pc == my_king:
            score += 150
            # King center control bonus
            rank = i // 4
            file = (i % 4) * 2 + rank % 2
            if 2 <= rank <= 5 and 2 <= file <= 5:
                score += 5
        elif pc == opp_man:
            score -= 100
            rank = i // 4
            if side == 'b':
                if rank == 7: score -= 5
                elif rank <= 2: score -= 10
            else:
                if rank == 0: score -= 5
                elif rank >= 5: score -= 10
        elif pc == opp_king:
            score -= 150
            rank = i // 4
            file = (i % 4) * 2 + rank % 2
            if 2 <= rank <= 5 and 2 <= file <= 5:
                score -= 5

    # Mobility bonus (crude: count pieces that can move)
    my_pieces = sum(1 for pc in board if pc in (my_man, my_king))
    opp_pieces = sum(1 for pc in board if pc in (opp_man, opp_king))
    score += (my_pieces - opp_pieces) * 2

    return score

# Transposition table (simple dict)
TT = {}
NODES = 0
MAX_NODES = 50000  # Fixed node budget per move

def search(board, side, depth, alpha, beta):
    """Negamax with alpha-beta. Returns (score, best_move_str)."""
    global NODES
    NODES += 1
    if NODES >= MAX_NODES:
        return eval_board(board, side), None

    # Generate moves
    moves = gen_moves(board, side)
    if not moves:
        # No legal moves = loss
        return -10000 - depth, None

    if depth == 0:
        return eval_board(board, side), None

    best_move = None
    best_score = -100000

    # Simple move ordering: captures first (already sorted by gen_moves)
    for move_str in moves:
        # Apply move
        new_board = apply_move(board, move_str, side)
        # Recurse with flipped side
        score, _ = search(new_board, 'w' if side == 'b' else 'b', depth - 1, -beta, -alpha)
        score = -score

        if score > best_score:
            best_score = score
            best_move = move_str
            alpha = max(alpha, score)
            if alpha >= beta:
                break

    return best_score, best_move

def apply_move(board, move_str, side):
    """Apply move to board, return new board."""
    path = [move_str[i:i+2] for i in range(0, len(move_str), 2)]
    sq_to_idx = {sq_name(i): i for i in range(32)}
    idxs = [sq_to_idx[s] for s in path]
    new_board = board[:]
    pc = new_board[idxs[0]]
    new_board[idxs[0]] = '.'
    my_king = 'B' if side == 'b' else 'W'
    opp = 'wW' if side == 'b' else 'bB'

    is_capture = len(idxs) > 2
    for j in range(1, len(idxs)):
        if is_capture:
            # Find and remove jumped piece
            mid = find_mid(idxs[j-1], idxs[j])
            if mid != -1 and new_board[mid] in opp:
                new_board[mid] = '.'
        if j == len(idxs) - 1:
            to_rank = idxs[j] // 4
            if pc in 'bw' and ((side == 'b' and to_rank == 7) or (side == 'w' and to_rank == 0)):
                new_board[idxs[j]] = my_king
            else:
                new_board[idxs[j]] = pc
    return new_board

def find_mid(fr, to):
    """Find the square between fr and to (for captures)."""
    # They should be 2 steps apart diagonally
    fr_rank, fr_file = fr // 4, (fr % 4) * 2 + (fr // 4) % 2
    to_rank, to_file = to // 4, (to % 4) * 2 + (to // 4) % 2
    dr = (to_rank - fr_rank) // 2
    df = (to_file - fr_file) // 2
    mid_rank = fr_rank + dr
    mid_file = fr_file + df
    # Convert back to index
    for i in range(32):
        r = i // 4
        f = (i % 4) * 2 + r % 2
        if r == mid_rank and f == mid_file:
            return i
    return -1

def choose_move(board, side, legal_moves):
    """Choose best move using iterative deepening with fixed node budget."""
    global NODES, MAX_NODES
    NODES = 0

    # If only one legal move, play it
    if len(legal_moves) == 1:
        return legal_moves[0]

    # Iterative deepening
    best_move = legal_moves[0]
    for depth in range(1, 100):
        if NODES >= MAX_NODES:
            break
        score, move = search(board, side, depth, -100000, 100000)
        if move:
            best_move = move
        if abs(score) > 9000:  # Near win/loss
            break

    return best_move

def post(path, body):
    req = urllib.request.Request(
        ENV_URL + path,
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")

def main():
    while True:
        g = post("/game", {})
        if g["status"] == "done":
            break
        while g["status"] == "your_move":
            board, side, _ = parse_pos(g["position"])
            move = choose_move(board, side, g["legal_moves"])
            g = post("/move", {"game": g["game"], "move": move})
        print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
    print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)

if __name__ == "__main__":
    main()
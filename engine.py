#!/usr/bin/env python3
"""
Checkers engine for tiny-checkers-01-run-20261201
Full-featured development version, to be minified to main.py
"""

import json
import os
import sys
import urllib.error
import urllib.request

# Environment
ENV_URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL not set")

# Square mapping: 32 dark squares in rank-file order from Black's side
# a1 c1 e1 g1 b2 d2 f2 h2 a3 c3 e3 g3 b4 d4 f4 h4 a5 c5 e5 g5 b6 d6 f6 h6 a7 c7 e7 g7 b8 d8 f8 h8
FILES = "abcdefgh"
SQUARES = [
    "a1","c1","e1","g1","b2","d2","f2","h2",
    "a3","c3","e3","g3","b4","d4","f4","h4",
    "a5","c5","e5","g5","b6","d6","f6","h6",
    "a7","c7","e7","g7","b8","d8","f8","h8"
]
SQ_IDX = {s:i for i,s in enumerate(SQUARES)}

# Directions: (df, dr) for Black forward = +rank, White forward = -rank
# On dark squares only: Black man: up-left (-1,+1), up-right (+1,+1)
# White man: down-left (-1,-1), down-right (+1,-1)
# King: all 4 diagonals
DIRS_B = [(-1,1),(1,1)]      # Black man
DIRS_W = [(-1,-1),(1,-1)]    # White man
DIRS_K = [(-1,1),(1,1),(-1,-1),(1,-1)]  # King

# Precompute neighbors for each square and piece type
# neighbor[sq][dir] = target_sq or -1
# jump[sq][dir] = (mid_sq, land_sq) or (-1,-1)
NEIGH_B = [[-1]*2 for _ in range(32)]
NEIGH_W = [[-1]*2 for _ in range(32)]
NEIGH_K = [[-1]*4 for _ in range(32)]
JUMP_B  = [[(-1,-1)]*2 for _ in range(32)]
JUMP_W  = [[(-1,-1)]*2 for _ in range(32)]
JUMP_K  = [[(-1,-1)]*4 for _ in range(32)]

def rc_of(sq):
    """Return (file_idx, rank) for square name like 'c3'."""
    f = FILES.index(sq[0])
    r = int(sq[1]) - 1
    return f, r

def sq_of(f, r):
    """Return square name from file_idx (0-7) and rank (0-7), or None if not dark."""
    if 0 <= f < 8 and 0 <= r < 8 and (f + r) % 2 == 1:
        return FILES[f] + str(r + 1)
    return None

# Build move tables
for i, sq in enumerate(SQUARES):
    f, r = rc_of(sq)
    # Black man
    for d, (df, dr) in enumerate(DIRS_B):
        nf, nr = f + df, r + dr
        ns = sq_of(nf, nr)
        NEIGH_B[i][d] = SQ_IDX[ns] if ns else -1
        # Jump
        mf, mr = f + 2*df, r + 2*dr
        ms = sq_of(mf, mr)
        lf, lr = f + 3*df, r + 3*dr  # landing
        ls = sq_of(lf, lr)
        if ms and ls:
            JUMP_B[i][d] = (SQ_IDX[ms], SQ_IDX[ls])
    # White man
    for d, (df, dr) in enumerate(DIRS_W):
        nf, nr = f + df, r + dr
        ns = sq_of(nf, nr)
        NEIGH_W[i][d] = SQ_IDX[ns] if ns else -1
        mf, mr = f + 2*df, r + 2*dr
        ms = sq_of(mf, mr)
        lf, lr = f + 3*df, r + 3*dr
        ls = sq_of(lf, lr)
        if ms and ls:
            JUMP_W[i][d] = (SQ_IDX[ms], SQ_IDX[ls])
    # King
    for d, (df, dr) in enumerate(DIRS_K):
        nf, nr = f + df, r + dr
        ns = sq_of(nf, nr)
        NEIGH_K[i][d] = SQ_IDX[ns] if ns else -1
        mf, mr = f + 2*df, r + 2*dr
        ms = sq_of(mf, mr)
        lf, lr = f + 3*df, r + 3*dr
        ls = sq_of(lf, lr)
        if ms and ls:
            JUMP_K[i][d] = (SQ_IDX[ms], SQ_IDX[ls])

# Promotion ranks
PROM_B = {i for i, s in enumerate(SQUARES) if s[1] == '8'}
PROM_W = {i for i, s in enumerate(SQUARES) if s[1] == '1'}

# Piece values
MAN_VAL = 100
KING_VAL = 130

# Positional bonuses: advancement for men, center control, back rank guard
# Rank bonuses for men (indexed by rank 0-7)
RANK_BONUS_B = [0, 2, 4, 6, 8, 10, 12, 0]  # Black: higher rank = better, 0 at promotion (becomes king)
RANK_BONUS_W = [0, 12, 10, 8, 6, 4, 2, 0]  # White: lower rank = better
# King centralization
KING_CENTER = [0]*32
for i, s in enumerate(SQUARES):
    f, r = rc_of(s)
    # Center squares (d4, e4, d5, e5 area) get bonus
    dist = abs(f - 3.5) + abs(r - 3.5)
    KING_CENTER[i] = max(0, 6 - int(dist))
# Back rank guard (keep men on back rank to prevent opponent kings)
BACK_RANK_B = {i for i, s in enumerate(SQUARES) if s[1] == '1'}
BACK_RANK_W = {i for i, s in enumerate(SQUARES) if s[1] == '8'}
BACK_GUARD = 4

def parse_pos(pos_str):
    """Parse position string into board array, side to move, no_capture_plies."""
    parts = pos_str.split()
    board_str = parts[0]
    side = parts[1]  # 'b' or 'w'
    no_cap = int(parts[2]) if len(parts) > 2 else 0
    board = [c for c in board_str]
    return board, side, no_cap

def board_to_str(board):
    return ''.join(board)

def gen_moves(board, side):
    """Generate all legal moves for side. Returns list of (move_str, new_board, is_capture, captures_made).
    Move format: squares in sequence, e.g., 'c3d4' or 'a3c5e7'.
    Captures are compulsory."""
    moves = []
    captures = []

    if side == 'b':
        my_man, my_king = 'b', 'B'
        opp_man, opp_king = 'w', 'W'
        NEIGH = NEIGH_B
        JUMP = JUMP_B
        PROM = PROM_B
    else:
        my_man, my_king = 'w', 'W'
        opp_man, opp_king = 'b', 'B'
        NEIGH = NEIGH_W
        JUMP = JUMP_W
        PROM = PROM_W

    # First pass: find all captures
    for sq, piece in enumerate(board):
        if piece not in (my_man, my_king):
            continue
        is_king = piece == my_king
        dirs = 4 if is_king else 2
        jump_table = JUMP_K if is_king else JUMP
        for d in range(dirs):
            mid, land = jump_table[sq][d]
            if mid == -1:
                continue
            if board[mid] in (opp_man, opp_king) and board[land] == '.':
                # Found a capture, do recursive search for multi-jumps
                def dfs_multi(cur_sq, cur_board, path, captured):
                    new_captures = []
                    moved = False
                    jt = JUMP_K if (cur_board[cur_sq] == my_king or (cur_board[cur_sq] == my_man and cur_sq in PROM)) else JUMP
                    # Note: promotion during capture sequence ends the move
                    # But if we just promoted, we can't continue jumping
                    if cur_board[cur_sq] == my_man and cur_sq in PROM:
                        # Just promoted, can't continue
                        move_str = ''.join(SQUARES[s] for s in path)
                        new_captures.append((move_str, cur_board[:], True, captured))
                        return new_captures
                    for nd in range(4 if is_king else 2):
                        mid2, land2 = jt[cur_sq][nd]
                        if mid2 == -1:
                            continue
                        if cur_board[mid2] in (opp_man, opp_king) and cur_board[land2] == '.':
                            moved = True
                            nb = cur_board[:]
                            nb[cur_sq] = '.'
                            nb[mid2] = '.'
                            # Check promotion on landing
                            promoted = False
                            if nb[land2] == my_man and land2 in PROM:
                                nb[land2] = my_king
                                promoted = True
                            else:
                                nb[land2] = cur_board[cur_sq]
                            new_captures.extend(dfs_multi(land2, nb, path + [land2], captured + 1))
                    if not moved:
                        move_str = ''.join(SQUARES[s] for s in path)
                        new_captures.append((move_str, cur_board[:], True, captured))
                    return new_captures

                nb = board[:]
                nb[sq] = '.'
                nb[mid] = '.'
                promoted = False
                if land in PROM and nb[land] == my_man:
                    nb[land] = my_king
                    promoted = True
                else:
                    nb[land] = piece
                if promoted:
                    move_str = SQUARES[sq] + SQUARES[land]
                    captures.append((move_str, nb, True, 1))
                else:
                    captures.extend(dfs_multi(land, nb, [sq, land], 1))

    if captures:
        return captures

    # No captures: generate quiet moves
    for sq, piece in enumerate(board):
        if piece not in (my_man, my_king):
            continue
        is_king = piece == my_king
        dirs = 4 if is_king else 2
        neigh_table = NEIGH_K if is_king else NEIGH
        for d in range(dirs):
            target = neigh_table[sq][d]
            if target != -1 and board[target] == '.':
                nb = board[:]
                nb[sq] = '.'
                promoted = False
                if target in PROM and piece == my_man:
                    nb[target] = my_king
                    promoted = True
                else:
                    nb[target] = piece
                move_str = SQUARES[sq] + SQUARES[target]
                moves.append((move_str, nb, False, 0))
    return moves

def evaluate(board, side):
    """Evaluate position from side's perspective. Positive = good for side."""
    score = 0
    opp = 'w' if side == 'b' else 'b'
    my_man, my_king = ('b', 'B') if side == 'b' else ('w', 'W')
    opp_man, opp_king = ('w', 'W') if side == 'b' else ('b', 'B')
    RANK_BONUS = RANK_BONUS_B if side == 'b' else RANK_BONUS_W
    BACK_RANK = BACK_RANK_B if side == 'b' else BACK_RANK_W

    for i, piece in enumerate(board):
        if piece == '.':
            continue
        r = i // 4
        if piece == my_man:
            score += MAN_VAL + RANK_BONUS[r]
            if i in BACK_RANK:
                score += BACK_GUARD
        elif piece == my_king:
            score += KING_VAL + KING_CENTER[i]
        elif piece == opp_man:
            score -= MAN_VAL + (RANK_BONUS_W[r] if side == 'b' else RANK_BONUS_B[r])
            if i in (BACK_RANK_W if side == 'b' else BACK_RANK_B):
                score -= BACK_GUARD
        elif piece == opp_king:
            score -= KING_VAL + KING_CENTER[i]
    return score

def negamax(board, side, depth, alpha, beta, nodes_searched):
    """Negamax with alpha-beta. Returns (score, best_move, nodes)."""
    nodes_searched[0] += 1
    moves = gen_moves(board, side)
    if not moves:
        # No legal moves = loss
        return -10000, None, nodes_searched[0]
    if depth == 0:
        return evaluate(board, side), None, nodes_searched[0]

    best_score = -100000
    best_move = None
    opp = 'w' if side == 'b' else 'b'

    # Move ordering: captures first, then promotions, then others
    def move_key(m):
        move_str, _, is_cap, caps = m
        if is_cap:
            return (-caps, 0)
        # Check promotion
        last_sq = SQ_IDX[move_str[-2:]]
        if last_sq in (PROM_B if side == 'b' else PROM_W):
            return (0, 0)
        return (1, 0)

    moves.sort(key=move_key)

    for move_str, new_board, is_cap, caps in moves:
        score, _, _ = negamax(new_board, opp, depth - 1, -beta, -alpha, nodes_searched)
        score = -score
        if score > best_score:
            best_score = score
            best_move = move_str
            if score > alpha:
                alpha = score
                if alpha >= beta:
                    break
    return best_score, best_move, nodes_searched[0]

def choose_move(board, side, max_depth=6, max_nodes=50000):
    """Iterative deepening search."""
    best_move = None
    nodes = [0]
    for depth in range(1, max_depth + 1):
        nodes[0] = 0
        score, move, n = negamax(board, side, depth, -100000, 100000, nodes)
        if move:
            best_move = move
        if nodes[0] >= max_nodes:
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
        board, side, _ = parse_pos(g["position"])
        legal = g["legal_moves"]
        # Use our search
        move = choose_move(board, side, max_depth=6, max_nodes=30000)
        # Fallback to legal move if search fails
        if move not in legal:
            move = legal[0]
        g = post("/move", {"game": g["game"], "move": move})
        print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
    print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)

if __name__ == "__main__":
    main()
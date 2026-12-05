#!/usr/bin/env python3
"""
Tiny Checkers Engine - 4KB entry for make.fun competition
Full legal move generation, negamax with alpha-beta, iterative deepening
"""

import json
import os
import sys
import urllib.request
import urllib.error

# Constants
ENV_URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL not set")
FILES = "abcdefgh"
SEED = int(os.environ.get("MAKEFUN_TRIAL_SEED", "0"))

# Deterministic RNG for tie-breaking
def rng():
    global SEED
    SEED = (SEED * 1103515245 + 12345) & 0x7fffffff
    return SEED

# Board: 32 squares, index 0-31 maps to a1,c1,e1,g1,b2,d2,f2,h2,a3...
# Square index -> (file, rank)
SQ_FILE = [(i % 4) * 2 + (i // 4) % 2 for i in range(32)]
SQ_RANK = [i // 4 for i in range(32)]

# Step and jump tables: [sq][dir] -> target_sq or -1
# dirs: 0=up-left, 1=up-right, 2=down-left, 3=down-right
STEP = [[-1]*4 for _ in range(32)]
JUMP = [[-1]*4 for _ in range(32)]
for sq in range(32):
    r, f = SQ_RANK[sq], SQ_FILE[sq]
    for d, (dr, df) in enumerate((-1,-1),(-1,1),(1,-1),(1,1)):
        r1, f1 = r + dr, f + df
        if 0 <= r1 < 8 and 0 <= f1 < 8:
            STEP[sq][d] = r1 * 4 + (f1 >> 1)
            r2, f2 = r1 + dr, f1 + df
            if 0 <= r2 < 8 and 0 <= f2 < 8:
                JUMP[sq][d] = r2 * 4 + (f2 >> 1)

# Direction ranges for pieces
# Black man: dirs 0,1 (forward); White man: dirs 2,3; King: all 4
DIR_FIRST = lambda p: 0 if p & 2 else (0 if p == 1 else 2)  # king=3, b_man=1, w_man=2
DIR_LAST  = lambda p: 3 if p & 2 else (1 if p == 1 else 3)

# Crown rank
CROWN_RANK = {1: 7, 2: 0}  # black promotes at rank 7, white at rank 0

# Piece-square tables (material: man=100, king=130)
# From Black's perspective, mirrored for White
PST_MAN = [
    0,  0,  0,  0,   # rank 1
    4,  4,  4,  4,   # rank 2
    8,  8,  8,  8,   # rank 3
    12, 12, 12, 12,  # rank 4
    16, 16, 16, 16,  # rank 5
    20, 20, 20, 20,  # rank 6
    24, 24, 24, 24,  # rank 7
    28, 28, 28, 28,  # rank 8 (crowned)
]
PST_KING = [
    6,  6,  6,  6,
    8,  8,  8,  8,
    10, 10, 10, 10,
    12, 12, 12, 12,
    14, 14, 14, 14,
    16, 16, 16, 16,
    18, 18, 18, 18,
    20, 20, 20, 20,
]

# Back rank guard squares (a1,c1,e1,g1 for Black; h8,f8,d8,b8 for White)
BACK_RANK = {1: {0,2,4,6}, 2: {25,27,29,31}}

# Position encoding: 32 chars (pieces) + side + quiet_plies
# Piece chars: . b B w W
PIECE_CHAR = ['.', 'b', 'B', '.', 'w', 'W']
CHAR_PIECE = {'.': 0, 'b': 1, 'B': 3, 'w': 2, 'W': 4}

def parse_position(text):
    """Parse position string into board array, side, quiet."""
    parts = text.split()
    squares, side_char, quiet = parts[0], parts[1], int(parts[2])
    board = [CHAR_PIECE[ch] for ch in squares]
    side = 1 if side_char == 'b' else 2
    return board, side, quiet

def position_text(board, side, quiet):
    """Encode position back to string."""
    return ''.join(PIECE_CHAR[p] for p in board) + f' {"b" if side==1 else "w"} {quiet}'

def square_name(sq):
    return FILES[SQ_FILE[sq]] + str(SQ_RANK[sq] + 1)

def move_to_str(path):
    return ''.join(square_name(sq) for sq in path)

# Move generation
def gen_captures(board, side, sq, path, captures, start_sq):
    """Recursively generate all multi-captures from sq."""
    piece = board[sq]
    is_king = piece & 2
    made_capture = False

    for d in range(DIR_FIRST(piece), DIR_LAST(piece) + 1):
        mid = STEP[sq][d]
        land = JUMP[sq][d]
        if mid == -1 or land == -1:
            continue
        mid_piece = board[mid]
        if mid_piece == 0 or (mid_piece & 1) == (side & 1):  # same color check
            continue
        if board[land] != 0:
            continue

        made_capture = True
        # Make capture
        board[sq] = 0
        board[mid] = 0
        board[land] = piece

        # Check for promotion
        promoted = False
        if not is_king and SQ_RANK[land] == CROWN_RANK[side]:
            board[land] = piece | 2
            promoted = True

        path.append(land)
        gen_captures(board, side, land, path, captures, start_sq)
        path.pop()

        # Undo
        board[land] = piece if not promoted else piece & 1
        board[mid] = mid_piece
        board[sq] = piece

    if not made_capture and len(path) > 1:
        captures.append(path[:])

def generate_moves(board, side):
    """Generate all legal moves for side. Returns list of move paths."""
    captures = []
    quiet_moves = []

    # Check for captures first (compulsory)
    for sq in range(32):
        piece = board[sq]
        if piece == 0 or (piece & 1) != (side & 1):
            continue
        path = [sq]
        gen_captures(board, side, sq, path, captures, sq)

    if captures:
        return captures

    # Quiet moves (steps)
    for sq in range(32):
        piece = board[sq]
        if piece == 0 or (piece & 1) != (side & 1):
            continue
        is_king = piece & 2
        for d in range(DIR_FIRST(piece), DIR_LAST(piece) + 1):
            land = STEP[sq][d]
            if land != -1 and board[land] == 0:
                # Check promotion
                new_piece = piece
                if not is_king and SQ_RANK[land] == CROWN_RANK[side]:
                    new_piece = piece | 2
                quiet_moves.append([sq, land, new_piece])

    return quiet_moves

# Evaluation
def evaluate(board, side):
    """Static evaluation from side's perspective."""
    score = 0
    my_men = my_kings = opp_men = opp_kings = 0
    my_back = opp_back = 0

    for sq in range(32):
        piece = board[sq]
        if piece == 0:
            continue
        color = piece & 1
        is_king = piece & 2
        rank = SQ_RANK[sq]

        if color == (side & 1):
            if is_king:
                my_kings += 1
                score += 130 + PST_KING[sq]
            else:
                my_men += 1
                score += 100 + PST_MAN[sq]
                if sq in BACK_RANK[side]:
                    my_back += 1
        else:
            if is_king:
                opp_kings += 1
                score -= 130 + PST_KING[31 - sq]  # mirror for opponent
            else:
                opp_men += 1
                score -= 100 + PST_MAN[31 - sq]
                if sq in BACK_RANK[3 - side]:
                    opp_back += 1

    # Back rank guard bonus
    score += (my_back - opp_back) * 10

    # Mobility (approximate)
    my_moves = len(generate_moves(board, side))
    opp_moves = len(generate_moves(board, 3 - side))
    score += (my_moves - opp_moves) * 2

    # Endgame: encourage advancement when ahead
    if my_men + my_kings > opp_men + opp_kings:
        for sq in range(32):
            piece = board[sq]
            if piece == 1:  # black man
                score += SQ_RANK[sq] * 2
            elif piece == 2:  # white man
                score += (7 - SQ_RANK[sq]) * 2

    return score

# Search
NODES = 0
NODE_LIMIT = 50000  # Fixed node budget per move
KILLERS = [[0, 0] for _ in range(64)]
HISTORY = [[0]*32 for _ in range(32)]

def make_move(board, move):
    """Apply move to board. Returns (captured_pieces, promoted)."""
    if len(move) == 3:  # quiet move [from, to, new_piece]
        sq_from, sq_to, new_piece = move
        piece = board[sq_from]
        board[sq_from] = 0
        board[sq_to] = new_piece
        return [], piece != new_piece

    # Capture sequence
    captured = []
    path = move
    piece = board[path[0]]
    is_king = piece & 2
    for i in range(len(path) - 1):
        sq_from, sq_to = path[i], path[i+1]
        dr = (SQ_RANK[sq_to] - SQ_RANK[sq_from])
        df = (SQ_FILE[sq_to] - SQ_FILE[sq_from])
        mid_sq = (SQ_RANK[sq_from] + dr//2) * 4 + ((SQ_FILE[sq_from] + df//2) >> 1)
        captured.append((mid_sq, board[mid_sq]))
        board[mid_sq] = 0
    board[path[0]] = 0
    final_piece = piece
    if not is_king and SQ_RANK[path[-1]] == CROWN_RANK[piece & 1]:
        final_piece = piece | 2
    board[path[-1]] = final_piece
    return captured, piece != final_piece

def undo_move(board, move, captured, promoted):
    """Undo move on board."""
    if len(move) == 3:
        sq_from, sq_to, _ = move
        piece = board[sq_to]
        board[sq_to] = 0
        board[sq_from] = piece & 1 if promoted else piece
        return

    piece = board[move[-1]]
    board[move[-1]] = 0
    board[move[0]] = piece & 1 if promoted else piece
    for sq, pc in captured:
        board[sq] = pc

def order_moves(moves, board, side, depth):
    """Order moves: captures by victims, promotions, killers, history."""
    scored = []
    for m in moves:
        s = 0
        if len(m) > 2:  # capture
            # Count captured pieces
            victims = 0
            for i in range(len(m)-1):
                dr = SQ_RANK[m[i+1]] - SQ_RANK[m[i]]
                df = SQ_FILE[m[i+1]] - SQ_FILE[m[i]]
                mid = (SQ_RANK[m[i]] + dr//2) * 4 + ((SQ_FILE[m[i]] + df//2) >> 1)
                if board[mid]:
                    victims += 1
            s = 10000 + victims * 100
            # Promotion bonus
            piece = board[m[0]]
            if not (piece & 2) and SQ_RANK[m[-1]] == CROWN_RANK[side]:
                s += 500
        else:  # quiet
            s = 100
            from_sq, to_sq = m[0], m[1]
            # Killer moves
            if depth < 64:
                if m == KILLERS[depth][0]:
                    s += 900
                elif m == KILLERS[depth][1]:
                    s += 800
            # History
            s += HISTORY[from_sq][to_sq]
        scored.append((s, m))
    scored.sort(reverse=True)
    return [m for _, m in scored]

def negamax(board, side, depth, alpha, beta):
    global NODES
    NODES += 1
    if NODES >= NODE_LIMIT:
        return evaluate(board, side)

    moves = generate_moves(board, side)
    if not moves:
        return -100000  # No legal moves = loss

    if depth == 0:
        return evaluate(board, side)

    moves = order_moves(moves, board, side, depth)
    best = -100000

    for m in moves:
        captured, promoted = make_move(board, m)
        score = -negamax(board, 3-side, depth-1, -beta, -alpha)
        undo_move(board, m, captured, promoted)

        if score > best:
            best = score
            if score > alpha:
                alpha = score
                if alpha >= beta:
                    # Store killer
                    if depth < 64 and len(m) > 2:
                        if KILLERS[depth][0] != m:
                            KILLERS[depth][1] = KILLERS[depth][0]
                            KILLERS[depth][0] = m
                    # Update history
                    if len(m) == 3:
                        HISTORY[m[0]][m[1]] += depth * depth
                    break
    return best

def search_best_move(board, side):
    """Iterative deepening search with fixed node budget."""
    global NODES, KILLERS, HISTORY
    NODES = 0
    KILLERS = [[0, 0] for _ in range(64)]
    HISTORY = [[0]*32 for _ in range(32)]

    moves = generate_moves(board, side)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]

    best_move = moves[0]
    best_score = -100000

    for depth in range(1, 64):
        if NODES >= NODE_LIMIT:
            break
        alpha, beta = -100000, 100000
        for m in order_moves(moves, board, side, depth):
            captured, promoted = make_move(board, m)
            score = -negamax(board, 3-side, depth-1, -beta, -alpha)
            undo_move(board, m, captured, promoted)

            if score > best_score:
                best_score = score
                best_move = m
            if score > alpha:
                alpha = score
                if alpha >= beta:
                    break

    return best_move

# Env communication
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

def choose_move(position_text, legal_moves):
    """Select best move from legal moves using search."""
    board, side, quiet = parse_position(position_text)
    # Convert legal_moves to our format and search
    best = search_best_move(board, side)
    if best is None:
        return legal_moves[0]  # fallback
    return move_to_str(best)

# Main loop
while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        move = choose_move(g["position"], g["legal_moves"])
        g = post("/move", {"game": g["game"], "move": move})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)

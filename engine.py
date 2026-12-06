"""
Strong checkers engine in <= 4096 bytes.
English draughts (8x8), OpenSpiel rules.
Negamax with alpha-beta, iterative deepening, fixed node budget.
"""

import json
import os
import sys
import urllib.request
import urllib.error

ENV_URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL not set")
FILES = "abcdefgh"

# Square mapping: index -> (file, rank) for dark squares only
# Order: a1 c1 e1 g1 b2 d2 f2 h2 a3 c3 e3 g3 b4 d4 f4 h4 a5 c5 e5 g5 b6 d6 f6 h6 a7 c7 e7 g7 b8 d8 f8 h8
SQ2IDX = {}
IDX2SQ = []
for r in range(8):
    for f in range(8):
        if (r + f) % 2 == 1:  # dark squares
            idx = len(IDX2SQ)
            sq = FILES[f] + str(r + 1)
            SQ2IDX[sq] = idx
            IDX2SQ.append(sq)

# Directions: (df, dr) for moves. Men: forward only. Kings: all 4.
# Black moves up (rank+1), White moves down (rank-1)
DIRS = [(-1, 1), (1, 1), (-1, -1), (1, -1)]  # ul, ur, dl, dr from Black's view

# Precompute moves for each square and piece type
# For each square: steps and jumps for black man, white man, king
STEP = [[], [], []]  # 0=black man, 1=white man, 2=king
JUMP = [[], [], []]

for i, sq in enumerate(IDX2SQ):
    f = FILES.index(sq[0])
    r = int(sq[1]) - 1
    # Black man (moves up)
    for df, dr in DIRS[:2]:  # ul, ur
        nf, nr = f + df, r + dr
        if 0 <= nf < 8 and 0 <= nr < 8 and (nf + nr) % 2 == 1:
            STEP[0].append((i, SQ2IDX[FILES[nf] + str(nr + 1)]))
            # Jump
            jf, jr = f + 2*df, r + 2*dr
            if 0 <= jf < 8 and 0 <= jr < 8 and (jf + jr) % 2 == 1:
                JUMP[0].append((i, SQ2IDX[FILES[jf] + str(jr + 1)], SQ2IDX[FILES[nf] + str(nr + 1)]))
    # White man (moves down)
    for df, dr in DIRS[2:]:  # dl, dr
        nf, nr = f + df, r + dr
        if 0 <= nf < 8 and 0 <= nr < 8 and (nf + nr) % 2 == 1:
            STEP[1].append((i, SQ2IDX[FILES[nf] + str(nr + 1)]))
            jf, jr = f + 2*df, r + 2*dr
            if 0 <= jf < 8 and 0 <= jr < 8 and (jf + jr) % 2 == 1:
                JUMP[1].append((i, SQ2IDX[FILES[jf] + str(jr + 1)], SQ2IDX[FILES[nf] + str(nr + 1)]))
    # King (all 4 directions)
    for df, dr in DIRS:
        nf, nr = f + df, r + dr
        if 0 <= nf < 8 and 0 <= nr < 8 and (nf + nr) % 2 == 1:
            STEP[2].append((i, SQ2IDX[FILES[nf] + str(nr + 1)]))
            jf, jr = f + 2*df, r + 2*dr
            if 0 <= jf < 8 and 0 <= jr < 8 and (jf + jr) % 2 == 1:
                JUMP[2].append((i, SQ2IDX[FILES[jf] + str(jr + 1)], SQ2IDX[FILES[nf] + str(nr + 1)]))

# Piece-square tables (man and king, from Black's perspective)
# Material: man=100, king=130
# Advance bonus for men, center control for kings
PST_MAN = [0]*32
PST_KING = [0]*32
for i, sq in enumerate(IDX2SQ):
    r = int(sq[1]) - 1
    f = FILES.index(sq[0])
    # Man: advance toward promotion
    PST_MAN[i] = r * 4 if sq[0] in 'aceg' else r * 4  # simplified
    # King: center control
    PST_KING[i] = 10 - abs(f - 3.5) * 2 - abs(r - 3.5) * 2

def parse_pos(pos_str):
    """Parse position string into board array, side, ply."""
    parts = pos_str.split()
    board_str = parts[0]
    side = parts[1]  # 'b' or 'w'
    ply = int(parts[2])
    board = [0]*32
    for i, ch in enumerate(board_str):
        if ch == 'b': board[i] = 1   # black man
        elif ch == 'B': board[i] = 2 # black king
        elif ch == 'w': board[i] = -1 # white man
        elif ch == 'W': board[i] = -2 # white king
    return board, side, ply

def board_to_str(board, side, ply):
    """Convert board back to position string."""
    chars = []
    for v in board:
        if v == 1: chars.append('b')
        elif v == 2: chars.append('B')
        elif v == -1: chars.append('w')
        elif v == -2: chars.append('W')
        else: chars.append('.')
    return ''.join(chars) + f' {side} {ply}'

def gen_moves(board, side):
    """Generate all legal moves for side. Returns list of (move_str, captures_list)."""
    is_black = side == 'b'
    my_man = 1 if is_black else -1
    my_king = 2 if is_black else -2
    opp_man = -1 if is_black else 1
    opp_king = -2 if is_black else 2

    captures = []
    quiets = []

    # Check captures first (compulsory)
    for i, pc in enumerate(board):
        if pc not in (my_man, my_king): continue
        pt = 0 if pc == my_man else 2  # piece type index
        for fr, to, cap in JUMP[pt]:
            if fr != i: continue
            if board[cap] not in (opp_man, opp_king): continue
            if board[to] != 0: continue
            # Recursive multi-jump
            path = [(fr, to, cap)]
            def dfs(b, pos, path_so_far):
                new_caps = []
                for fr2, to2, cap2 in JUMP[pt]:
                    if fr2 != pos: continue
                    if b[cap2] not in (opp_man, opp_king): continue
                    if b[to2] != 0: continue
                    # Make jump
                    nb = b[:]
                    nb[fr2] = 0
                    nb[cap2] = 0
                    # Check for promotion
                    prom = False
                    if pt == 0:  # man
                        tr = int(IDX2SQ[to2][1]) - 1
                        if (is_black and tr == 7) or (not is_black and tr == 0):
                            prom = True
                    if prom:
                        nb[to2] = my_king
                        # Crowned - move ends
                        moves = [IDX2SQ[p[0]] for p in path_so_far] + [IDX2SQ[to2]]
                        captures.append((''.join(moves), [p[2] for p in path_so_far] + [cap2]))
                    else:
                        nb[to2] = pc
                        dfs(nb, to2, path_so_far + [(fr2, to2, cap2)])
            dfs(board[:], to, path)

    if captures:
        return captures

    # Quiet moves
    for i, pc in enumerate(board):
        if pc not in (my_man, my_king): continue
        pt = 0 if pc == my_man else 2
        for fr, to in STEP[pt]:
            if fr != i: continue
            if board[to] != 0: continue
            # Check promotion
            prom = False
            if pt == 0:
                tr = int(IDX2SQ[to][1]) - 1
                if (is_black and tr == 7) or (not is_black and tr == 0):
                    prom = True
            moves = [IDX2SQ[fr], IDX2SQ[to]]
            quiets.append((''.join(moves), []))

    return quiets

def make_move(board, move_str, side):
    """Apply move to board, return new board, new side, captures_made."""
    is_black = side == 'b'
    path = [move_str[i:i+2] for i in range(0, len(move_str), 2)]
    fr = SQ2IDX[path[0]]
    pc = board[fr]
    nb = board[:]
    nb[fr] = 0
    captures = 0

    for j in range(1, len(path)):
        to = SQ2IDX[path[j]]
        # Check if jump
        if abs(int(path[j][1]) - int(path[j-1][1])) == 2:
            # Find captured square
            mid_f = (FILES.index(path[j-1][0]) + FILES.index(path[j][0])) // 2
            mid_r = (int(path[j-1][1]) + int(path[j][1])) // 2
            cap = SQ2IDX[FILES[mid_f] + str(mid_r)]
            nb[cap] = 0
            captures += 1
        # Check promotion
        if j == len(path) - 1 and abs(pc) == 1:  # man
            tr = int(path[j][1]) - 1
            if (is_black and tr == 7) or (not is_black and tr == 0):
                pc = 2 if is_black else -2
        nb[to] = pc

    new_side = 'w' if is_black else 'b'
    return nb, new_side, captures

def evaluate(board, side):
    """Evaluate position from side's perspective."""
    is_black = side == 'b'
    score = 0
    my_men = my_kings = opp_men = opp_kings = 0

    for i, pc in enumerate(board):
        if pc == 1:  # black man
            score += 100 + PST_MAN[i]
            my_men += 1
        elif pc == 2:  # black king
            score += 130 + PST_KING[i]
            my_kings += 1
        elif pc == -1:  # white man
            score -= 100 + PST_MAN[31-i]  # flipped
            opp_men += 1
        elif pc == -2:  # white king
            score -= 130 + PST_KING[31-i]
            opp_kings += 1

    # Mobility bonus
    my_moves = len(gen_moves(board, side))
    opp_moves = len(gen_moves(board, 'w' if is_black else 'b'))
    score += (my_moves - opp_moves) * 2

    # King safety / back rank
    if is_black:
        if board[SQ2IDX['a1']] == 1: score += 5
        if board[SQ2IDX['g1']] == 1: score += 5
    else:
        if board[SQ2IDX['h8']] == -1: score += 5
        if board[SQ2IDX['b8']] == -1: score += 5

    return score if is_black else -score

# Search
NODES = 0
MAX_NODES = 50000
KILLERS = {}
HISTORY = {}

def search(board, side, depth, alpha, beta, ply=0):
    global NODES
    NODES += 1
    if NODES > MAX_NODES:
        return evaluate(board, side)

    moves = gen_moves(board, side)
    if not moves:
        return -10000 + ply  # loss

    # Move ordering: captures first, then by history
    moves.sort(key=lambda m: (len(m[1]) > 0, HISTORY.get(m[0], 0)), reverse=True)

    best = -10000
    for move_str, caps in moves:
        nb, ns, _ = make_move(board, move_str, side)
        score = -search(nb, ns, depth-1, -beta, -alpha, ply+1)
        if score > best:
            best = score
            if score > alpha:
                alpha = score
                if alpha >= beta:
                    # Store killer and history
                    if depth not in KILLERS: KILLERS[depth] = []
                    if move_str not in KILLERS[depth]:
                        KILLERS[depth].insert(0, move_str)
                        if len(KILLERS[depth]) > 2: KILLERS[depth].pop()
                    HISTORY[move_str] = HISTORY.get(move_str, 0) + depth * depth
                    break
    return best

def choose_move(board, side, legal_moves):
    """Choose best move using iterative deepening with node budget."""
    global NODES, MAX_NODES, KILLERS, HISTORY
    NODES = 0
    KILLERS = {}
    HISTORY = {}

    # Parse legal moves from env
    legal_set = set(legal_moves)

    # Quick check: if only one legal move, play it
    if len(legal_moves) == 1:
        return legal_moves[0]

    # Iterative deepening
    best_move = legal_moves[0]
    for depth in range(1, 20):
        if NODES >= MAX_NODES:
            break
        alpha, beta = -10000, 10000
        for move_str, caps in gen_moves(board, side):
            if move_str not in legal_set: continue
            nb, ns, _ = make_move(board, move_str, side)
            score = -search(nb, ns, depth-1, -beta, -alpha)
            if score > alpha:
                alpha = score
                best_move = move_str
                if alpha >= beta: break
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

# Main loop
while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        board, side, ply = parse_pos(g["position"])
        move = choose_move(board, side, g["legal_moves"])
        g = post("/move", {"game": g["game"], "move": move})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)
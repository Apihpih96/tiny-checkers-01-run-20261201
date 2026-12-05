#!/usr/bin/env python3
"""Compact checkers engine - correct version for minification."""

import json, os, sys, urllib.request, urllib.error

U = os.environ.get("MAKEFUN_ENV_URL") or sys.exit()
S = int(os.environ.get("MAKEFUN_TRIAL_SEED", "0"))

def rng():
    global S
    S = (S * 1103515245 + 12345) & 0x7fffffff
    return S

FILES = "abcdefgh"
RANKS = "12345678"

def sq_name(i):
    r = i // 4
    f = (i % 4) * 2 + r % 2
    return FILES[f] + RANKS[r]

# neighbors: [NW, NE, SW, SE] for each of 32 squares
NB = [
    [-1,-1,4,5],[-1,-1,5,6],[-1,-1,6,7],[-1,-1,7,-1],
    [0,1,8,9],[1,2,9,10],[2,3,10,11],[3,-1,11,-1],
    [4,5,12,13],[5,6,13,14],[6,7,14,15],[7,-1,15,-1],
    [8,9,16,17],[9,10,17,18],[10,11,18,19],[11,-1,19,-1],
    [12,13,20,21],[13,14,21,22],[14,15,22,23],[15,-1,23,-1],
    [16,17,24,25],[17,18,25,26],[18,19,26,27],[19,-1,27,-1],
    [20,21,28,29],[21,22,29,30],[22,23,30,31],[23,-1,31,-1],
    [24,25,-1,-1],[25,26,-1,-1],[26,27,-1,-1],[27,-1,-1,-1],
]

def parse_pos(s):
    b, t, n = s.split()
    return list(b), t, int(n)

def gen_moves(board, side):
    if side == 'b':
        my_man, my_king = 'b', 'B'
        opp_man, opp_king = 'w', 'W'
        fwd = (2, 3)  # SW, SE
    else:
        my_man, my_king = 'w', 'W'
        opp_man, opp_king = 'b', 'B'
        fwd = (0, 1)  # NW, NE
    opp = opp_man + opp_king

    captures = []
    # Find initial captures
    for i, pc in enumerate(board):
        if pc == my_man:
            for d in fwd:
                mid = NB[i][d]
                if mid != -1 and board[mid] in opp:
                    land = NB[mid][d]
                    if land != -1 and board[land] == '.':
                        captures.append((i, mid, land))
        elif pc == my_king:
            for d in range(4):
                mid = NB[i][d]
                if mid != -1 and board[mid] in opp:
                    land = NB[mid][d]
                    if land != -1 and board[land] == '.':
                        captures.append((i, mid, land))

    if captures:
        # Expand multi-captures recursively
        def expand(b, start, path, taken):
            results = []
            pc = b[start]
            is_king = pc in 'BW'
            dirs = range(4) if is_king else fwd
            found = False
            for d in dirs:
                mid = NB[path[-1]][d]
                if mid != -1 and b[mid] in opp and mid not in taken:
                    land = NB[mid][d]
                    if land != -1 and b[land] == '.':
                        found = True
                        nb = b[:]
                        nb[path[-1]] = '.'
                        nb[mid] = '.'
                        promotes = False
                        if pc == my_man and ((side == 'b' and land >= 28) or (side == 'w' and land <= 3)):
                            nb[land] = my_king
                            promotes = True
                        else:
                            nb[land] = pc
                        if promotes:
                            results.append((path + [land], taken + [mid]))
                        else:
                            results.extend(expand(nb, start, path + [land], taken + [mid]))
            if not found:
                results.append((path, taken))
            return results

        all_caps = []
        for start, mid, land in captures:
            nb = board[:]
            nb[start] = '.'
            nb[mid] = '.'
            pc = board[start]
            if pc == my_man and ((side == 'b' and land >= 28) or (side == 'w' and land <= 3)):
                nb[land] = my_king
                all_caps.append(([start, land], [mid]))
            else:
                nb[land] = pc
                all_caps.extend(expand(nb, start, [start, land], [mid]))

        all_caps.sort(key=lambda x: (-len(x[1]), rng()))
        return [''.join(sq_name(i) for i in p) for p, _ in all_caps]

    # Simple steps
    steps = []
    for i, pc in enumerate(board):
        if pc == my_man:
            for d in fwd:
                to = NB[i][d]
                if to != -1 and board[to] == '.':
                    steps.append((i, to))
        elif pc == my_king:
            for d in range(4):
                to = NB[i][d]
                if to != -1 and board[to] == '.':
                    steps.append((i, to))

    def step_key(m):
        fr, to = m
        pc = board[fr]
        to_rank = to // 4
        crowns = pc == my_man and ((side == 'b' and to_rank == 7) or (side == 'w' and to_rank == 0))
        is_king = pc in 'BW'
        return (not crowns, is_king, rng())
    steps.sort(key=step_key)
    return [''.join(sq_name(i) for i in m) for m in steps]

def eval_board(board, side):
    if side == 'b':
        my_man, my_king = 'b', 'B'
        opp_man, opp_king = 'w', 'W'
    else:
        my_man, my_king = 'w', 'W'
        opp_man, opp_king = 'b', 'B'
    score = 0
    for i, pc in enumerate(board):
        r = i // 4
        f = (i % 4) * 2 + r % 2
        center = 2 <= r <= 5 and 2 <= f <= 5
        if pc == my_man:
            score += 100
            if side == 'b':
                if r == 0: score += 5
                elif r >= 5: score += 10
            else:
                if r == 7: score += 5
                elif r <= 2: score += 10
        elif pc == my_king:
            score += 150
            if center: score += 5
        elif pc == opp_man:
            score -= 100
            if side == 'b':
                if r == 7: score -= 5
                elif r <= 2: score -= 10
            else:
                if r == 0: score -= 5
                elif r >= 5: score -= 10
        elif pc == opp_king:
            score -= 150
            if center: score -= 5
    my_cnt = sum(1 for v in board if v in (my_man, my_king))
    opp_cnt = sum(1 for v in board if v in (opp_man, opp_king))
    score += (my_cnt - opp_cnt) * 2
    return score

NODES = 0
MAX_NODES = 40000

def apply_move(board, move_str, side):
    path = [move_str[i:i+2] for i in range(0, len(move_str), 2)]
    idx = []
    for s in path:
        for i in range(32):
            if sq_name(i) == s:
                idx.append(i)
                break
    nb = board[:]
    pc = nb[idx[0]]
    nb[idx[0]] = '.'
    my_king = 'B' if side == 'b' else 'W'
    opp = 'wW' if side == 'b' else 'bB'
    is_cap = len(idx) > 2
    for j in range(1, len(idx)):
        if is_cap:
            # find mid square
            fr, to = idx[j-1], idx[j]
            for m in range(32):
                if m in nb: continue
                fr_r, fr_f = fr // 4, (fr % 4) * 2 + fr // 4 % 2
                to_r, to_f = to // 4, (to % 4) * 2 + to // 4 % 2
                m_r, m_f = m // 4, (m % 4) * 2 + m // 4 % 2
                if m_r * 2 == fr_r + to_r and m_f * 2 == fr_f + to_f:
                    if nb[m] in opp:
                        nb[m] = '.'
                    break
        if j == len(idx) - 1:
            to_rank = idx[j] // 4
            if pc in 'bw' and ((side == 'b' and to_rank == 7) or (side == 'w' and to_rank == 0)):
                nb[idx[j]] = my_king
            else:
                nb[idx[j]] = pc
    return nb

def search(board, side, depth, alpha, beta):
    global NODES
    NODES += 1
    if NODES >= MAX_NODES:
        return eval_board(board, side), None

    moves = gen_moves(board, side)
    if not moves:
        return -10000 - depth, None
    if depth == 0:
        return eval_board(board, side), None

    best_move = None
    best_score = -100000
    for m in moves:
        nb = apply_move(board, m, side)
        ns = 'w' if side == 'b' else 'b'
        score, _ = search(nb, ns, depth - 1, -beta, -alpha)
        score = -score
        if score > best_score:
            best_score = score
            best_move = m
            alpha = max(alpha, score)
            if alpha >= beta:
                break
    return best_score, best_move

def choose_move(board, side, legal):
    global NODES
    if len(legal) == 1:
        return legal[0]
    best = legal[0]
    for d in range(1, 50):
        NODES = 0
        score, move = search(board, side, d, -100000, 100000)
        if move:
            best = move
        if abs(score) > 9000:
            break
        if NODES >= MAX_NODES:
            break
    return best

def http_post(path, body):
    req = urllib.request.Request(
        U + path, data=json.dumps(body).encode(),
        headers={"content-type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")

while True:
    g = http_post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        board, side, _ = parse_pos(g["position"])
        move = choose_move(board, side, g["legal_moves"])
        g = http_post("/move", {"game": g["game"], "move": move})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)
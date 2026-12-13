import os


D = 0
L = 1
R = 2
U = 3
INF = 1 << 30


def build_tables():
    neighbours = []
    for pos in range(16):
        row = pos >> 2
        col = pos & 3
        neighbours.append((
            pos + 4 if row < 3 else -1,
            pos - 1 if col > 0 else -1,
            pos + 1 if col < 3 else -1,
            pos - 4 if row > 0 else -1,
        ))

    manhattan = [0] * 256
    goal_row = [0] * 16
    goal_col = [0] * 16
    for tile in range(1, 16):
        goal_row[tile] = (tile - 1) >> 2
        goal_col[tile] = (tile - 1) & 3
        for pos in range(16):
            manhattan[(tile << 4) | pos] = abs(goal_row[tile] - (pos >> 2)) + abs(goal_col[tile] - (pos & 3))

    pair_tables = []
    pair_refs = []
    around = [[] for _ in range(16)]
    for row in range(4):
        cells = [4 * row + col for col in range(4)]
        for i in range(4):
            for j in range(i + 1, 4):
                a = cells[i]
                b = cells[j]
                table = [0] * 256
                for ta in range(1, 16):
                    if goal_row[ta] != row:
                        continue
                    for tb in range(1, 16):
                        if goal_row[tb] == row and goal_col[ta] > goal_col[tb]:
                            table[(ta << 4) | tb] = 2
                index = len(pair_tables)
                pair_tables.append(table)
                pair_refs.append((a, b))
                around[a].append((index, a, b))
                around[b].append((index, a, b))

    for col in range(4):
        cells = [4 * row + col for row in range(4)]
        for i in range(4):
            for j in range(i + 1, 4):
                a = cells[i]
                b = cells[j]
                table = [0] * 256
                for ta in range(1, 16):
                    if goal_col[ta] != col:
                        continue
                    for tb in range(1, 16):
                        if goal_col[tb] == col and goal_row[ta] > goal_row[tb]:
                            table[(ta << 4) | tb] = 2
                index = len(pair_tables)
                pair_tables.append(table)
                pair_refs.append((a, b))
                around[a].append((index, a, b))
                around[b].append((index, a, b))

    around_tables = [tuple((pair_tables[index], a, b) for index, a, b in pairs) for pairs in around]
    return neighbours, manhattan, pair_tables, pair_refs, around_tables


NEIGHBOURS, MANHATTAN, PAIR_TABLES, PAIR_REFS, AROUND = build_tables()
INVERSE = (U, R, L, D)
MOVE_TRANS = bytes.maketrans(b"\x00\x01\x02\x03", b"DLRU")


def heuristic(board):
    h = 0
    for pos in range(16):
        tile = board[pos]
        h += MANHATTAN[(tile << 4) | pos]
    for table, (a, b) in zip(PAIR_TABLES, PAIR_REFS):
        h += table[(board[a] << 4) | board[b]]
    return h


def solve_board(board, blank):
    start_h = heuristic(board)
    if start_h == 0:
        return ""

    bound = start_h
    path = bytearray(128)
    neighbours = NEIGHBOURS
    manhattan = MANHATTAN
    around = AROUND
    inverse = INVERSE

    while True:
        next_bound = INF
        solution_length = 0

        def dfs(pos, depth, h, previous):
            nonlocal next_bound, solution_length
            if h == 0:
                solution_length = depth
                return True
            if depth + h > bound:
                value = depth + h
                if value < next_bound:
                    next_bound = value
                return False

            first = 0
            moves = neighbours[pos]
            while first < 4:
                if previous >= 0 and first == inverse[previous]:
                    first += 1
                    continue
                new_pos = moves[first]
                if new_pos < 0:
                    first += 1
                    continue
                tile = board[new_pos]
                old_conflict = 0
                for table, a, b in around[new_pos]:
                    old_conflict += table[(board[a] << 4) | board[b]]
                board[pos] = tile
                board[new_pos] = 0
                new_conflict = 0
                for table, a, b in around[pos]:
                    new_conflict += table[(board[a] << 4) | board[b]]
                new_h = h + manhattan[(tile << 4) | pos] - manhattan[(tile << 4) | new_pos] + new_conflict - old_conflict
                path[depth] = first
                if dfs(new_pos, depth + 1, new_h, first):
                    return True
                board[pos] = 0
                board[new_pos] = tile
                first += 1
            return False

        if dfs(blank, 0, start_h, -1):
            return bytes(path[:solution_length]).translate(MOVE_TRANS).decode()
        if next_bound == INF:
            return "unsolvable"
        bound = next_bound


def solvable(board):
    inversions = 0
    blank = 0
    for i in range(16):
        value = board[i]
        if value == 0:
            blank = i
            continue
        for j in range(i + 1, 16):
            other = board[j]
            if other and other < value:
                inversions += 1
    row_from_bottom = 4 - (blank >> 2)
    return (inversions + row_from_bottom) & 1 == 1


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(input_dir)[0]
    stem = name[:-3]
    tokens = open(os.path.join(input_dir, name), "rb").read().split()
    count = int(tokens[0])
    answers = {}
    output = []
    offset = 1
    for _ in range(count):
        board = [int(value) for value in tokens[offset:offset + 16]]
        offset += 16
        key = bytes(board)
        answer = answers.get(key)
        if answer is None:
            blank = board.index(0)
            if not solvable(board):
                answer = "unsolvable"
            else:
                answer = solve_board(board[:], blank)
            answers[key] = answer
        output.append(answer)
    with open(os.path.join(output_dir, stem + ".out"), "w", newline="\n") as handle:
        handle.write("\n".join(output) + "\n")


if __name__ == "__main__":
    main()

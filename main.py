import os, sys

TRANS_BITS = bytes(48 if i == 35 else 49 for i in range(256))
TRANS_CELL = bytes(0 if i == 35 else i for i in range(256))
# byte -> 8 mark bytes (bit j -> 1 if set else 46) for fallback conversion
UNPACK = [bytes(1 if (b >> j) & 1 else 46 for j in range(8)) for b in range(256)]


def solve_bidir(rows, R, C, sr, sc, er, ec):
    W = C + 2
    g = bytearray(W * (R + 2))
    tr = TRANS_CELL
    for i, row in enumerate(rows):
        o = (i + 1) * W + 1
        g[o:o + C] = row.translate(tr)
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    g[s] = 1
    g[e] = 2
    fa = [s]
    fb = [e]
    da = db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            nf = []
            ap = nf.append
            for x in fa:
                y = x - 1; v = g[y]
                if v == 2: return da + db
                if v > 2: g[y] = 1; ap(y)
                y = x + 1; v = g[y]
                if v == 2: return da + db
                if v > 2: g[y] = 1; ap(y)
                y = x - W; v = g[y]
                if v == 2: return da + db
                if v > 2: g[y] = 1; ap(y)
                y = x + W; v = g[y]
                if v == 2: return da + db
                if v > 2: g[y] = 1; ap(y)
            fa = nf
        else:
            db += 1
            nf = []
            ap = nf.append
            for x in fb:
                y = x - 1; v = g[y]
                if v == 1: return da + db
                if v > 2: g[y] = 2; ap(y)
                y = x + 1; v = g[y]
                if v == 1: return da + db
                if v > 2: g[y] = 2; ap(y)
                y = x - W; v = g[y]
                if v == 1: return da + db
                if v > 2: g[y] = 2; ap(y)
                y = x + W; v = g[y]
                if v == 1: return da + db
                if v > 2: g[y] = 2; ap(y)
            fb = nf
    return -1


def solve_bit(rows, R, C, sr, sc, er, ec, manh):
    W = C + 2
    pad = b'0' * W
    parts = [pad]
    ap = parts.append
    tr = TRANS_BITS
    for row in rows:
        ap(b'0' + row.translate(tr) + b'0')
    ap(pad)
    bits = b''.join(parts)
    remaining = int(bits[::-1], 2)
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    front = 1 << s
    target = 1 << e
    remaining ^= front
    d = 0
    cap = 3 * manh + 1200
    while front:
        if d == 250 and front.bit_count() < 60:
            return None  # corridor-like: caller restarts with cell bidir
        if d >= manh and (d - manh) & 1 == 0 and front & target:
            return d
        if d == cap and front.bit_count() < 400:
            break
        front = ((front << 1) | (front >> 1) | (front << W) | (front >> W)) & remaining
        remaining ^= front
        d += 1
    else:
        return -1
    if not front:
        return -1
    # Corridor fallback: convert visited set to a byte grid and continue
    # single-direction level BFS from the current frontier.
    N = W * (R + 2)
    g = bytearray(N)
    trc = TRANS_CELL
    for i, row in enumerate(rows):
        o = (i + 1) * W + 1
        g[o:o + C] = row.translate(trc)
    # visited = open cells no longer in remaining (S included); mark 1.
    # remaining bits: 1 = unvisited open. Build marks from remaining bytes:
    rb = remaining.to_bytes((N + 7) // 8, 'little')
    marks = b''.join(UNPACK[b] for b in rb)[:N]
    # byte-parallel: g holds 0 wall / >2 open; expand open bytes to 0xFF mask
    openmask = int.from_bytes(bits.translate(bytes(0 if i == 48 else 1 for i in range(256))), 'little') * 255
    g = bytearray((int.from_bytes(marks, 'little') & openmask).to_bytes(N, 'little'))
    g[e] = 2
    # frontier cells from front bits
    fa = []
    f = front
    while f:
        lsb = f & -f
        fa.append(lsb.bit_length() - 1)
        f ^= lsb
    for x in fa:
        g[x] = 1
    while fa:
        d += 1
        nf = []
        ap2 = nf.append
        for x in fa:
            y = x - 1; v = g[y]
            if v == 2: return d
            if v > 2: g[y] = 1; ap2(y)
            y = x + 1; v = g[y]
            if v == 2: return d
            if v > 2: g[y] = 1; ap2(y)
            y = x - W; v = g[y]
            if v == 2: return d
            if v > 2: g[y] = 1; ap2(y)
            y = x + W; v = g[y]
            if v == 2: return d
            if v > 2: g[y] = 1; ap2(y)
        fa = nf
    return -1


def solve_maze(chunk):
    rows = chunk.split(b'\n')
    if rows and rows[-1] == b'':
        rows.pop()
    R = len(rows)
    C = len(rows[0])
    si = chunk.find(83)
    ei = chunk.find(69)
    sr = chunk.count(10, 0, si)
    sc = si - chunk.rfind(10, 0, si) - 1
    er = chunk.count(10, 0, ei)
    ec = ei - chunk.rfind(10, 0, ei) - 1
    manh = abs(sr - er) + abs(sc - ec)
    walls = chunk.count(35)
    if walls == 0:
        return manh
    n = R * C
    if n < 4000 or walls * 5 >= n * 2:  # small, or >=40% walls: corridors/dense
        return solve_bidir(rows, R, C, sr, sc, er, ec)
    ans = solve_bit(rows, R, C, sr, sc, er, ec, manh)
    if ans is None:
        return solve_bidir(rows, R, C, sr, sc, er, ec)
    return ans


def main():
    if len(sys.argv) > 2:
        inp, outp = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir('/input')[0]
        inp = '/input/' + name
        outp = '/output/' + name.rsplit('.', 1)[0] + '.out'
    with open(inp, 'rb') as fh:
        data = fh.read()
    chunks = data.split(b'\n\n')
    ans = [str(solve_maze(c)) for c in chunks if c.strip(b'\n')]
    with open(outp, 'w') as fh:
        fh.write('\n'.join(ans) + '\n')


if __name__ == '__main__':
    main()

import os

_CACHE = {}


def _tables(n):
    t = _CACHE.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(ps))
        units = [tuple(r * n + c for c in range(n)) for r in range(n)]
        units += [tuple(r * n + c for r in range(n)) for c in range(n)]
        below = [0] * 10
        above = [0] * 10
        for v in range(1, 10):
            below[v] = (1 << v) - 2
            above[v] = ~((1 << (v + 1)) - 2)
        ru = [i // n for i in range(n * n)]
        cu = [n + i % n for i in range(n * n)]
        t = (peers, units, below, above, (1 << (n + 1)) - 2, ru, cu)
        _CACHE[n] = t
    return t


def solve(n, grid, ineq):
    peers, units, below, above, full, ru, cu = _tables(n)
    m = n * n
    less_nb = [[] for _ in range(m)]
    greater_nb = [[] for _ in range(m)]
    for a, b in ineq:
        less_nb[a].append(b)
        greater_nb[b].append(a)
    dom = [(1 << g) if g else full for g in grid]

    def propagate(dom, queue):
        inq = bytearray(m)
        dirty = bytearray(2 * n)
        for i in queue:
            inq[i] = 1
            dirty[ru[i]] = 1
            dirty[cu[i]] = 1
        while True:
            while queue:
                i = queue.pop()
                inq[i] = 0
                d = dom[i]
                if not d:
                    return False
                for j in less_nb[i]:
                    dj = dom[j]
                    nd = d & below[dj.bit_length() - 1]
                    if nd != d:
                        if not nd:
                            return False
                        dom[i] = nd
                        d = nd
                        dirty[ru[i]] = 1
                        dirty[cu[i]] = 1
                        if not inq[i]:
                            queue.append(i)
                            inq[i] = 1
                    nj = dj & above[(d & -d).bit_length() - 1]
                    if nj != dj:
                        if not nj:
                            return False
                        dom[j] = nj
                        dirty[ru[j]] = 1
                        dirty[cu[j]] = 1
                        if not inq[j]:
                            queue.append(j)
                            inq[j] = 1
                for j in greater_nb[i]:
                    dj = dom[j]
                    nd = d & above[(dj & -dj).bit_length() - 1]
                    if nd != d:
                        if not nd:
                            return False
                        dom[i] = nd
                        d = nd
                        dirty[ru[i]] = 1
                        dirty[cu[i]] = 1
                        if not inq[i]:
                            queue.append(i)
                            inq[i] = 1
                    nj = dj & below[d.bit_length() - 1]
                    if nj != dj:
                        if not nj:
                            return False
                        dom[j] = nj
                        dirty[ru[j]] = 1
                        dirty[cu[j]] = 1
                        if not inq[j]:
                            queue.append(j)
                            inq[j] = 1
                if d & (d - 1) == 0:
                    for p in peers[i]:
                        dp = dom[p]
                        if dp & d:
                            nd = dp & ~d
                            if not nd:
                                return False
                            dom[p] = nd
                            dirty[ru[p]] = 1
                            dirty[cu[p]] = 1
                            if not inq[p]:
                                queue.append(p)
                                inq[p] = 1
            assigns = []
            for ui in range(2 * n):
                if not dirty[ui]:
                    continue
                dirty[ui] = 0
                unit = units[ui]
                once = 0
                more = 0
                union = 0
                for cell in unit:
                    dd = dom[cell]
                    union |= dd
                    more |= once & dd
                    once = (once | dd) & ~more
                if union != full:
                    return False
                while once:
                    b = once & -once
                    once ^= b
                    for cell in unit:
                        if dom[cell] & b:
                            if dom[cell] != b:
                                assigns.append((cell, b))
                            break
            if not assigns:
                return True
            for cell, bit in assigns:
                if dom[cell] & bit == 0:
                    return False
                if dom[cell] != bit:
                    dom[cell] = bit
                    dirty[ru[cell]] = 1
                    dirty[cu[cell]] = 1
                    if not inq[cell]:
                        queue.append(cell)
                        inq[cell] = 1

    def dfs(dom, queue):
        if not propagate(dom, queue):
            return None
        bi = -1
        best = 99
        for i in range(m):
            c = dom[i].bit_count()
            if 1 < c < best:
                best = c
                bi = i
                if c == 2:
                    break
        if bi < 0:
            return dom
        d = dom[bi]
        bits = []
        while d:
            b = d & -d
            bits.append(b)
            d ^= b
        if greater_nb[bi] and not less_nb[bi]:
            bits.reverse()
        for b in bits:
            nd = dom[:]
            nd[bi] = b
            r = dfs(nd, [bi])
            if r is not None:
                return r
        return None

    return dfs(dom, list(range(m)))


def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [f for f in os.listdir(inp) if f.endswith(".in")][0]
    with open(inp + "/" + name, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    pos = 1
    lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            ineq.append((nums[pos] * n + nums[pos + 1],
                         nums[pos + 2] * n + nums[pos + 3]))
            pos += 4
        dom = solve(n, grid, ineq)
        for r in range(n):
            base = r * n
            lines.append(" ".join(str(dom[base + c].bit_length() - 1)
                                   for c in range(n)))
    outpath = out + "/" + name[:-3] + ".out"
    with open(outpath, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    os.chmod(outpath, 0o644)


if __name__ == "__main__":
    main()

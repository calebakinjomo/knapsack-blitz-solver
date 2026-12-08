"""0/1 knapsack solver — exact, fast, stdlib only.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one max total value per case to /output/<id>.out.

Per case the cheapest exact method for the bound the case meets is used:
  * capacity DP  (n * W small)      — C-speed slice/map updates
  * value DP     (n * total value small) — same trick, min-weight table
  * meet-in-the-middle (n <= 30)   — pruned halves + binary search
  * all-fit      (total usable weight <= W) — the sum, O(n)
A dominance-free Pareto frontier is kept as a defensive fallback only.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def solve_cap(items, W):
    """DP over capacities. dp[c] = best value with weight exactly <= c."""
    dp = [0] * (W + 1)
    lim = W + 1
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v
                  for a, b in zip(dp[w:], dp[:lim - w])]
    return dp[W]


def solve_val(items, W, V):
    """DP over values. dp[v] = min weight achieving value v."""
    dp = [INF] * (V + 1)
    dp[0] = 0
    lim = V + 1
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w
                  for a, b in zip(dp[v:], dp[:lim - v])]
    # largest v with dp[v] <= W; dp[0] == 0 always qualifies.
    ok = list(map(W.__ge__, dp))
    return V - ok[::-1].index(True)


def solve_mitm(items, W):
    """Meet in the middle: pruned subset lists, binary search."""
    h = len(items) // 2
    left = items[:h]
    right = items[h:]

    res = [(0, 0)]
    for w, v in left:
        res += [(a + w, b + v) for a, b in res if a + w <= W]
    left = res

    res = [(0, 0)]
    for w, v in right:
        res += [(a + w, b + v) for a, b in res if a + w <= W]
    res.sort()
    rw = []
    rv = []
    best = -1
    for w, v in res:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)

    ans = 0
    br = bisect_right
    for w, v in left:
        i = br(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def solve_pareto(items, W):
    """Defensive fallback: nondominated (weight, value) frontier."""
    pairs = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in pairs if a + w <= W]
        # sort by weight asc, value desc so only the best value per weight survives
        merged = sorted(pairs + cand, key=lambda p: (p[0], -p[1]))
        out = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                out.append((a, b))
        pairs = out
    return pairs[-1][1]


def solve_case(items, W):
    """items: list of (weight, value) as read. Returns max total value."""
    usable = []
    sum_w = 0
    sum_v = 0
    for w, v in items:
        if w <= W and v:
            usable.append((w, v))
            sum_w += w
            sum_v += v
    n = len(usable)
    if n == 0:
        return 0
    if sum_w <= W:
        return sum_v

    cap_cost = n * W if n * W <= 2000000 else None
    val_cost = n * sum_v if n * sum_v <= 2000000 else None
    # MITM: ~2**(n/2) Python-level subset ops; weight x4 vs a C DP cell.
    mitm_cost = (1 << (n // 2 + 1)) * 4 if n <= 34 else None

    best = None
    method = 0  # 0 cap, 1 val, 2 mitm
    if cap_cost is not None:
        best = cap_cost
    if val_cost is not None and (best is None or val_cost < best):
        best = val_cost
        method = 1
    if mitm_cost is not None and (best is None or mitm_cost < best):
        best = mitm_cost
        method = 2

    if method == 0 and cap_cost is not None:
        return solve_cap(usable, W)
    if method == 1 and val_cost is not None:
        return solve_val(usable, W, sum_v)
    if method == 2 and mitm_cost is not None:
        return solve_mitm(usable, W)
    return solve_pareto(usable, W)


def main():
    names = os.listdir("/input")
    name = names[0]
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    p = 0
    T = nums[p]
    p += 1
    out = []
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        items = [(nums[p + 2 * i], nums[p + 2 * i + 1]) for i in range(N)]
        p += 2 * N
        out.append(str(solve_case(items, W)))
    os.makedirs("/output", exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open("/output/" + stem + ".out", "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()

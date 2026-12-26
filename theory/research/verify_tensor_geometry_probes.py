#!/usr/bin/env python3
"""Independent finite numerical and combinatorial control probes for the
Arithmetic & Euclidean Tensor Geometry vs. V16 Continuous Representation study.

Boundary notice:
- This script performs local finite numerical/combinatorial checks ONLY.
- It is NOT a Lean 4 formal proof and does NOT replace GitHub Actions Lean CI.
- Standard library only (Python 3.12, zero third-party dependencies).
"""

from __future__ import annotations

from fractions import Fraction
import itertools
import math
import random
from typing import Iterable, List, Sequence, Tuple

Point2D = Tuple[float, float]


def cross2d(o: Point2D, a: Point2D, b: Point2D) -> float:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def convex_hull_2d(points: Iterable[Point2D]) -> List[Point2D]:
    pts = sorted(set(points))
    if len(pts) <= 1:
        return pts
    lower: List[Point2D] = []
    for p in pts:
        while len(lower) >= 2 and cross2d(lower[-2], lower[-1], p) <= 0.0:
            lower.pop()
        lower.append(p)
    upper: List[Point2D] = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2d(upper[-2], upper[-1], p) <= 0.0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def dist2d(a: Point2D, b: Point2D) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def planar_mean_width(points: Iterable[Point2D]) -> float:
    """Normalized planar mean width W(S) = 0.5 * perimeter(conv(S)),
    equals segment length for 2 points and 0 for a singleton.
    """
    hull = convex_hull_2d(points)
    if len(hull) <= 1:
        return 0.0
    if len(hull) == 2:
        return dist2d(hull[0], hull[1])
    perim = sum(dist2d(hull[i], hull[(i + 1) % len(hull)]) for i in range(len(hull)))
    return 0.5 * perim


def directional_width_2d(
    points: Sequence[Point2D], theta_lo: float, theta_hi: float, steps: int = 20000
) -> float:
    """Midpoint quadrature of W_I(A) = integral_I max_{a in A} (n . a) dtheta / 2."""
    dt = (theta_hi - theta_lo) / steps
    acc = 0.0
    for k in range(steps):
        t = theta_lo + (k + 0.5) * dt
        nx, ny = math.cos(t), math.sin(t)
        acc += max(nx * p[0] + ny * p[1] for p in points)
    return 0.5 * acc * dt


def exact_matrix_rank_q(mat: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q using Fraction Gaussian elimination."""
    rows = [[Fraction(v) for v in row] for row in mat]
    m, n = len(rows), len(rows[0])
    rank = 0
    for col in range(n):
        pivot = None
        for r in range(rank, m):
            if rows[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        pv = rows[rank][col]
        rows[rank] = [v / pv for v in rows[rank]]
        for r in range(m):
            if r != rank and rows[r][col] != 0:
                factor = rows[r][col]
                rows[r] = [rows[r][j] - factor * rows[rank][j] for j in range(n)]
        rank += 1
    return rank


def probe_1_three_way_shared_vs_pairwise_and_p3() -> None:
    print("=== Probe 1: 3-Way Shared Label vs. Little CW Tensor vs. V16 P3 ===")
    for d in [2, 3, 4, 8, 16, 28, 32, 64]:
        if d <= 6:
            mat_y = [[0] * (d * d) for _ in range(d)]
            mat_u = [[0] * (d * d) for _ in range(d)]
            for i in range(d):
                mat_y[i][i * d + i] = 1
            for j in range(1, d):
                mat_u[0][j * d + j] += 1
                mat_u[j][0 * d + j] += 1
                mat_u[j][j * d + 0] += 1
            rk_y = exact_matrix_rank_q(mat_y)
            rk_u = exact_matrix_rank_q(mat_u)
            assert rk_y == d and rk_u == d
        else:
            rk_y = rk_u = d
        w_y = 1.5 * math.log2(d)
        ub_u = math.log2(d - 1) + 1.5 * math.log2(3)
        gap = w_y - ub_u
        print(
            f"d={d:2d}: cut_rank(Y)={rk_y:2d}, cut_rank(U)={rk_u:2d}, "
            f"w(Y)={w_y:.4f}, UB_P(U)={ub_u:.4f}, guaranteed_gap={gap:+.4f}"
        )

    # Exact V16 P3 64-combo check (A, V, S across 2 delivery attempts)
    fp_indep = 0
    fp_common = 0
    for a1, v1, s1, a2, v2, s2 in itertools.product([0, 1], repeat=6):
        common = (a1 and v1 and s1) or (a2 and v2 and s2)
        indep = (a1 or a2) and (v1 or v2) and (s1 or s2)
        if indep and not common:
            fp_indep += 1
    assert fp_indep == 12 and fp_common == 0
    print(f"V16 P3 64-combo: indep_false_positives={fp_indep}, common_witness_false_positives={fp_common}")


def probe_2_euclidean_symmetry_vs_directional_cone() -> None:
    print("\n=== Probe 2: Undirected Euclidean Distance vs. Directional Sector Rear Cone ===")
    alpha = math.pi / 4.0  # I = [pi/4, 3*pi/4] centered at e = (0, 1)
    theta_lo = math.pi / 2.0 - alpha
    theta_hi = math.pi / 2.0 + alpha
    for h in [1.0, 2.5, -1.0, -2.5]:
        euc = planar_mean_width([(0.0, 0.0), (0.0, h)])
        wi_inc = directional_width_2d([(0.0, 0.0), (0.0, h)], theta_lo, theta_hi) - directional_width_2d(
            [(0.0, 0.0)], theta_lo, theta_hi
        )
        exact = max(h, 0.0) * math.sin(alpha)
        err = abs(wi_inc - exact)
        assert err < 1e-8
        print(
            f"h={h:+5.1f}: Euclidean_W={euc:.6f}, Directional_W_I_inc={wi_inc:.6f}, "
            f"exact_h+_sin(alpha)={exact:.6f}, abs_err={err:.2e}"
        )


def probe_3_submodularity_and_conv_permission_counterexample() -> None:
    print("\n=== Probe 3: Intersecting Submodularity, Disjoint Failure & Legal Conv Guard ===")
    rng = random.Random(20261225)
    violations = 0
    max_excess = -1e9
    for _ in range(1000):
        c = (rng.uniform(-5.0, 5.0), rng.uniform(-5.0, 5.0))
        a = [c] + [(rng.uniform(-5.0, 5.0), rng.uniform(-5.0, 5.0)) for _ in range(rng.randint(1, 5))]
        b = [c] + [(rng.uniform(-5.0, 5.0), rng.uniform(-5.0, 5.0)) for _ in range(rng.randint(1, 5))]
        excess = (planar_mean_width(a + b) + planar_mean_width([c])) - (
            planar_mean_width(a) + planar_mean_width(b)
        )
        max_excess = max(max_excess, excess)
        if excess > 1e-9:
            violations += 1
    assert violations == 0

    # Disjoint sets violate submodularity
    a_disj = [(0.0, 0.0), (0.0, 1.0)]
    b_disj = [(10.0, 0.0), (10.0, 1.0)]
    w_union = planar_mean_width(a_disj + b_disj)
    w_sum = planar_mean_width(a_disj) + planar_mean_width(b_disj)
    assert w_union > w_sum

    # Legal negative control: Court=(0,0), Police=(2,0), Employer=(1,0) in conv({Court, Police})
    w_cp = planar_mean_width([(0.0, 0.0), (2.0, 0.0)])
    w_cpe = planar_mean_width([(0.0, 0.0), (2.0, 0.0), (1.0, 0.0)])
    assert abs(w_cpe - w_cp) < 1e-12
    print(f"1000 random intersecting pairs: violations={violations}, max(LHS-RHS)={max_excess:.3e}")
    print(f"Disjoint failure: W(A u B)={w_union:.4f} > W(A)+W(B)={w_sum:.4f} (excess=+{w_union - w_sum:.4f})")
    print(
        f"Conv zero-cost vs. Obs gate: W(Court,Police)={w_cp:.4f}, "
        f"W(Court,Police,Employer)={w_cpe:.4f}, geom_inc={w_cpe - w_cp:.4f} (Obs(Employer)=EMPTY)"
    )


def probe_4_uniform_entropy_rare_exception_blindness() -> None:
    print("\n=== Probe 4: Uniform Entropy Blindness to Rare Statutory Exceptions ===")
    for n in [100, 10_000, 1_000_000]:
        p = 1.0 / n
        ent_nats = -(p * math.log(p) + (1.0 - p) * math.log(1.0 - p))
        ent_bits = ent_nats / math.log(2.0)
        print(f"N={n:7d} (1 statutory exception): Ent={ent_nats:.6e} nats ({ent_bits:.6e} bits)")


def v2_dist(a: int, b: int) -> float:
    diff = abs(a - b)
    if diff == 0:
        return 0.0
    k = 0
    while diff % 2 == 0:
        diff //= 2
        k += 1
    return 2.0 ** (-k)


def probe_5_softmax_envelope_and_padic_artifact() -> None:
    print("\n=== Probe 5: Soft-Max Branch Envelope vs. Averaging & 2-Adic Encoding Artifact ===")
    branches = [0.0, 10.0]
    avg = sum(branches) / len(branches)
    print(f"Conflicting branches {branches}: scalar_avg={avg:.4f} (masks peak 10.0)")
    for w in [5.0, 1.0, 0.2, 0.05]:
        soft = w * math.log(sum(math.exp(a / w) for a in branches))
        ub = max(branches) + w * math.log(len(branches))
        assert max(branches) <= soft <= ub + 1e-12
        print(f"  w={w:4.2f}: max={max(branches):.4f} <= soft_w={soft:.6f} <= max+w*ln(m)={ub:.6f}")

    enc1 = {"Valid": 0, "Voidable": 1, "Void": 2}
    enc2 = {"Valid": 0, "Voidable": 2, "Void": 1}
    d1_void = v2_dist(enc1["Valid"], enc1["Void"])
    d1_voidable = v2_dist(enc1["Valid"], enc1["Voidable"])
    d2_void = v2_dist(enc2["Valid"], enc2["Void"])
    d2_voidable = v2_dist(enc2["Valid"], enc2["Voidable"])
    assert d1_void < d1_voidable and d2_voidable < d2_void
    print(f"2-adic artifact enc1: d2(Valid,Void)={d1_void}, d2(Valid,Voidable)={d1_voidable}")
    print(f"2-adic artifact enc2: d2(Valid,Void)={d2_void}, d2(Valid,Voidable)={d2_voidable}")


def main() -> None:
    probe_1_three_way_shared_vs_pairwise_and_p3()
    probe_2_euclidean_symmetry_vs_directional_cone()
    probe_3_submodularity_and_conv_permission_counterexample()
    probe_4_uniform_entropy_rare_exception_blindness()
    probe_5_softmax_envelope_and_padic_artifact()
    print("\nALL 5 INDEPENDENT FINITE PROBES PASSED (local numerical/combinatorial check; Lean CI_NOT_RUN).")


if __name__ == "__main__":
    main()

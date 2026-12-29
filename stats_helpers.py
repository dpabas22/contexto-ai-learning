"""Small statistics helper: a 95% range for "k out of n".

Wilson score interval. It behaves well for small counts like 3 out of 3.
"""
from math import sqrt


def wilson(k, n, z=1.96):
    """Return (low, high) as fractions between 0 and 1 for k successes out of n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def fmt(k, n):
    """Text like '3/3 (95% range 44-100%)'."""
    lo, hi = wilson(k, n)
    return f"{k}/{n} (95% range {round(lo * 100)}-{round(hi * 100)}%)"


if __name__ == "__main__":
    # quick self-check with known values
    assert fmt(3, 3) == "3/3 (95% range 44-100%)", fmt(3, 3)
    assert fmt(0, 5).startswith("0/5 (95% range 0-")
    print(fmt(3, 3), "|", fmt(7, 20), "|", fmt(0, 5))

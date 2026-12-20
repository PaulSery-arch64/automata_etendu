from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Tuple


def is_prefix_free(code: Sequence[str]) -> bool:
    words = sorted(set(code), key=lambda w: (len(w), w))
    for i, u in enumerate(words):
        for v in words[i + 1 :]:
            if v.startswith(u):
                return False
    return True


def is_suffix_free(code: Sequence[str]) -> bool:
    words = sorted(set(code), key=lambda w: (len(w), w))
    for i, u in enumerate(words):
        for v in words[i + 1 :]:
            if v.endswith(u):
                return False
    return True


def is_biprefix(code: Sequence[str]) -> bool:
    return is_prefix_free(code) and is_suffix_free(code)


def unique_decode(code: Sequence[str], encoded: str) -> Optional[List[str]]:
    """Décodage glouton/DP pour un code préfixe ; renvoie None si ambigu ou invalide."""
    code_set = set(code)
    n = len(encoded)
    dp: List[Optional[List[str]]] = [None] * (n + 1)
    dp[0] = []
    for i in range(n):
        if dp[i] is None:
            continue
        for w in code_set:
            if encoded.startswith(w, i):
                cand = dp[i] + [w]
                if dp[i + len(w)] is None:
                    dp[i + len(w)] = cand
                elif dp[i + len(w)] != cand:
                    return None
    return dp[n]

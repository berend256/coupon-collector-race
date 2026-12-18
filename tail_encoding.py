#!/usr/bin/env python3
"""Numerical check of Theorem 5 in 'The Coupon Collectors' Race'.

Simulate k independent coupon collectors with n coupon types each. Record
only first discoveries, in round order and then original player-label order.
Read the discovery sequence backwards until all players have appeared,
then canonically relabel the backward word by first appearance.

For each canonical word w, Theorem 5 predicts the limiting probability
P(C_k=w) = k! / k**len(w). This is a simulation, not a proof.
"""

import math
import random
from collections import Counter
from itertools import product

K = 3
N = 200
SIMULATIONS = 20000
REPORTED_WORDS = 15
RANDOM_SEED = 1
N_VALUES = (50, 100, 200, 400)


def canonical_encode(sequence):
    """Relabel symbols 1,2,... in their order of first appearance."""
    labels = {}
    result = []
    for symbol in sequence:
        if symbol not in labels:
            labels[symbol] = len(labels) + 1
        result.append(labels[symbol])
    return tuple(result)


def is_canonical(word, k):
    """Test membership in Omega_k, including the final-first-k condition."""
    if not word or any(x not in range(1, k + 1) for x in word):
        return False
    seen = set()
    for index, symbol in enumerate(word):
        if symbol not in seen:
            if symbol != len(seen) + 1:
                return False
            seen.add(symbol)
            if symbol == k and index != len(word) - 1:
                return False
    return len(seen) == k


def top_canonical_words(k, count):
    """Enumerate shortest canonical words, breaking length ties lexically."""
    result = []
    length = k
    while len(result) < count:
        for word in product(range(1, k + 1), repeat=length):
            if is_canonical(word, k):
                result.append(word)
                if len(result) == count:
                    break
        length += 1
    return result


def simulate_race(k, n, rng):
    """Return the canonical encoding of one complete discrete race."""
    collections = [set() for _ in range(k)]
    completion_round = [None] * k
    discoveries = []
    completed_count = 0
    round_number = 0

    while completed_count < k:
        round_number += 1
        for player in range(k):
            # No further discoveries are possible after completion.
            if completion_round[player] is not None:
                continue
            coupon = rng.randrange(n)
            if coupon not in collections[player]:
                collections[player].add(coupon)
                discoveries.append(player)
                if len(collections[player]) == n:
                    completion_round[player] = round_number
                    completed_count += 1

    # The secondary key resolves equal completion rounds by player label.
    order = sorted(range(k), key=lambda p: (completion_round[p], p))
    rank = {player: index + 1 for index, player in enumerate(order)}
    relabeled = [rank[player] for player in discoveries]

    # Each player's final discovery is their completion discovery.
    # Therefore the first backward occurrence of the winner is the
    # last *new* player encountered, and marks the start of the tail.
    seen = set()
    backward_tail = []
    for label in reversed(relabeled):
        backward_tail.append(label)
        seen.add(label)
        if len(seen) == k:
            break

    word = canonical_encode(backward_tail)
    if not is_canonical(word, k):
        raise RuntimeError(f"Invalid canonical encoding: {word}")
    return word


def verify(k=K, n=N, simulations=SIMULATIONS, reported_words=REPORTED_WORDS):
    """Compare empirical word frequencies with the limiting law."""
    if k < 2 or k > 9 or n < 1 or simulations < 1 or reported_words < 1:
        raise ValueError("Require 2 <= k <= 9, n >= 1, simulations >= 1, reported_words >= 1")
    rng = random.Random(RANDOM_SEED)
    frequencies = Counter(simulate_race(k, n, rng) for _ in range(simulations))
    words = top_canonical_words(k, reported_words)

    print("NUMERICAL CHECK OF THEOREM 5")
    print(f"k={k}, n={n}, races={simulations}, seed={RANDOM_SEED}")
    print("Limit: P(C_k=w) = k! / k**len(w) for w in Omega_k")
    print("Finite-n frequencies also have Monte Carlo sampling error.\n")
    print(f"{'Word':<12}{'Length':<9}{'Empirical':<14}{'Limit':<14}{'Abs.error':<14}")
    print("-" * 63)
    max_error = 0.0
    empirical_mass = 0.0
    limiting_mass = 0.0
    for word in words:
        empirical = frequencies[word] / simulations
        limit = math.factorial(k) / k ** len(word)
        error = abs(empirical - limit)
        max_error = max(max_error, error)
        empirical_mass += empirical
        limiting_mass += limit
        print(f"{''.join(map(str, word)):<12}{len(word):<9}{empirical:<14.6f}{limit:<14.6f}{error:<14.6f}")
    print(f"\nMaximum absolute error among listed words: {max_error:.6f}")
    print(f"Empirical mass of listed words: {empirical_mass:.6f}")
    print(f"Limiting mass of listed words: {limiting_mass:.6f}")
    print(f"Distinct observed words: {len(frequencies)}")


def sweep_n(k=K, n_values=N_VALUES, simulations=SIMULATIONS):
    """Compare selected words across n, using fresh reproducible samples.

    The same limiting probabilities apply to every row. Differences need
    not decrease monotonically because Monte Carlo noise remains present.
    """
    if k < 2 or k > 9 or simulations < 1 or not n_values or any(n < 1 for n in n_values):
        raise ValueError("Require 2 <= k <= 9, positive n values and simulations")
    selected = ((1, 2, 3), (1, 1, 2, 3), (1, 2, 1, 3)) if k == 3 else tuple(top_canonical_words(k, 3))
    # Use one random stream per n; its seed is fixed for reproducibility.
    print("\nSWEEP OVER INCREASING n")
    print(f"k={k}, {simulations} races per n, base seed={RANDOM_SEED}")
    print("Selected words and limiting probabilities:")
    for w in selected:
        print(f"  {''.join(map(str, w))}: {math.factorial(k) / k ** len(w):.6f}")
    print("\n" + f"{'n':>6} {'P(123)':>11} {'P(1123)':>11} {'P(1213)':>11} {'Max error':>12} {'SE(123)':>10}" if k == 3 else "\n" + f"{'n':>6} {'Max error':>12}")
    print("-" * (67 if k == 3 else 24))
    words = top_canonical_words(k, REPORTED_WORDS)
    for n in n_values:
        rng = random.Random(RANDOM_SEED + n)
        counts = Counter(simulate_race(k, n, rng) for _ in range(simulations))
        max_error = max(abs(counts[w] / simulations - math.factorial(k) / k ** len(w)) for w in words)
        if k == 3:
            values = [counts[w] / simulations for w in selected]
            p = math.factorial(k) / k ** len(selected[0])
            se = math.sqrt(p * (1 - p) / simulations)
            print(f"{n:6d} {values[0]:11.6f} {values[1]:11.6f} {values[2]:11.6f} {max_error:12.6f} {se:10.6f}")
        else:
            print(f"{n:6d} {max_error:12.6f}")
    print("\nMax error is over the first", REPORTED_WORDS, "canonical words.")
    print("Sampling noise means individual errors need not decrease with n.")


if __name__ == "__main__":
    verify()
    sweep_n()

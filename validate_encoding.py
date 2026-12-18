#!/usr/bin/env python3

"""
validate_encoding.py

VALIDATION OF THE CANONICAL TAIL ENCODING

This program accompanies the paper
"The Coupon Collectors' Race".

PURPOSE
-------

The program checks the construction of the canonical
encoding R_n of the tail of a coupon-collector race.

It performs two tests:

TEST 1: REPRODUCIBLE RANDOM RACE

    Simulate a race between K independent coupon
    collectors, each collecting N coupon types.

    Record the discoveries, determine the finishing
    order, extract the tail, and construct R_n.

    Print the intermediate results so that the
    construction can be inspected.

TEST 2: TARGETED EDGE CASE

    Use a deliberately constructed discovery sequence
    with a known finishing order.

    The example includes:
      - repeated discoveries by one player;
      - two players completing in the same round;
      - discoveries preceding the actual tail.

    Verify that the backward scan extracts exactly
    the intended tail and produces the expected
    canonical encoding.

IMPORTANT
---------

The program tests the construction of R_n.

It does not test the limiting distribution of R_n.
That requires separate statistical simulations.
"""

import random


# ============================================================
# PARAMETERS
# ============================================================

K = 3
N = 20

# Fixing the seed makes the simulated race reproducible.
random.seed(1)


# ============================================================
# SIMULATE ONE RACE
# ============================================================

def simulate_race(k, n):
    """
    Simulate a complete coupon-collector race.

    Each player receives one coupon per round.

    A discovery occurs when a player receives a
    coupon type not previously collected by that player.

    Only discoveries are recorded.

    Returns
    -------
    discoveries:
        Chronological sequence of player identities.

    completion_round:
        Round in which each player completes
        their collection.

    Internally, players are numbered 0,...,k-1.
    """

    collections = [set() for _ in range(k)]

    completed = [False] * k

    completion_round = [None] * k

    discoveries = []

    round_num = 0
    num_completed = 0

    while num_completed < k:

        round_num += 1

        # Process players in increasing label order.
        # This also determines the order of discoveries
        # occurring in the same round.

        for player in range(k):

            coupon = random.randrange(n)

            if coupon not in collections[player]:

                collections[player].add(coupon)

                discoveries.append(player)

                # Check whether this discovery completes
                # the player's collection.

                if (
                    len(collections[player]) == n
                    and not completed[player]
                ):

                    completed[player] = True

                    completion_round[player] = round_num

                    num_completed += 1

    return discoveries, completion_round


# ============================================================
# DETERMINE FINISHING POSITIONS
# ============================================================

def finishing_positions(completion_round):
    """
    Assign finishing ranks 1,...,k.

    Rank 1 is the winner.
    Rank k is the last finisher.

    If players complete in the same round, the player
    with the smaller original label is ranked first.

    This agrees with the paper's convention for
    ordering events occurring in the same round.
    """

    order = sorted(
        range(len(completion_round)),
        key=lambda p: (completion_round[p], p)
    )

    pos = {}

    for rank, player in enumerate(order, start=1):

        pos[player] = rank

    return pos


# ============================================================
# CONSTRUCT THE CANONICAL ENCODING
# ============================================================

def construct_Rn(discoveries, finishing_pos, k):
    """
    Construct the canonical encoding R_n.

    STEP 1
    Relabel players according to finishing position.

    STEP 2
    Scan the discovery sequence backwards.

    Stop when every player has appeared.

    Why does this identify the correct tail?

    Every player's final discovery is precisely the
    discovery that completes that player's collection.

    The winner finishes first, so their final discovery
    is the earliest among the players' final discoveries.

    Consequently, the backward scan encounters the
    winner last among the k players.

    STEP 3
    Reverse the scanned word to recover the tail in
    chronological order.

    STEP 4
    Canonically relabel the BACKWARD word.

    Since the players are numbered by finishing order,
    their first appearances in the backward word occur
    in the order k,k-1,...,1.

    Therefore the canonical relabeling is

        r -> k-r+1.

    The resulting word belongs to Omega_k.
    """

    # Relabel by finishing position.

    relabeled = [
        finishing_pos[player]
        for player in discoveries
    ]

    # Scan backwards until all players have appeared.

    seen = set()
    backwards_word = []

    for label in reversed(relabeled):

        backwards_word.append(label)

        seen.add(label)

        if len(seen) == k:
            break

    if len(seen) != k:
        raise ValueError(
            "Discovery sequence does not contain all players."
        )

    # Recover the chronological tail.

    tail_word = list(reversed(backwards_word))

    # Canonical encoding of the BACKWARD word.
    #
    # Notice that we encode backwards_word,
    # not tail_word.

    encoded = [
        k - r + 1
        for r in backwards_word
    ]

    return relabeled, backwards_word, tail_word, encoded


# ============================================================
# TEST 1: REPRODUCIBLE RANDOM RACE
# ============================================================

def test_random_race():

    print()
    print("=" * 70)
    print("TEST 1: REPRODUCIBLE RANDOM RACE")
    print("=" * 70)

    print()
    print(f"K = {K}, N = {N}, random seed = 1")

    discoveries, completion_round = simulate_race(K, N)

    finishing_pos = finishing_positions(completion_round)

    (
        relabeled,
        backwards_word,
        tail_word,
        encoded
    ) = construct_Rn(
        discoveries,
        finishing_pos,
        K
    )

    print()
    print("Completion rounds:")

    for p in range(K):
        print(
            f"original player {p+1}: "
            f"round {completion_round[p]}"
        )

    print()
    print("Finishing positions:")

    for p in range(K):
        print(
            f"original player {p+1}: "
            f"rank {finishing_pos[p]}"
        )

    print()
    print("Last 40 discoveries after relabeling:")
    print(relabeled[-40:])

    print()
    print("Backward scan word:")
    print(backwards_word)

    print()
    print("Tail word (chronological order):")
    print(tail_word)

    print()
    print("Encoded word R_n:")
    print(encoded)

    print()
    print("As a string:")
    print("".join(str(x) for x in encoded))

    # Check basic structural properties of Omega_k.

    assert set(encoded) == set(range(1, K + 1))

    assert encoded[-1] == K

    first_appearances = []
    seen = set()

    for x in encoded:
        if x not in seen:
            seen.add(x)
            first_appearances.append(x)

    assert first_appearances == list(range(1, K + 1))

    print()
    print("Structural checks: PASS")


# ============================================================
# TEST 2: TARGETED EDGE CASE
# ============================================================

def test_edge_case():
    """
    Test the extraction procedure on a known sequence.

    There are three players, internally labeled 0,1,2.

    Their completion rounds are:

        player 0: round 8
        player 1: round 5
        player 2: round 8

    Thus the finishing order is:

        player 1, player 0, player 2.

    Players 0 and 2 finish in the same round.
    Their original labels determine their order.

    The chronological discovery sequence is:

        0,1,2,0,2,1,2,2,0,2

    The final discoveries occur at:

        player 1: index 5
        player 0: index 8
        player 2: index 9

    These indices are zero-based.

    Therefore the tail begins at index 5:

        1,2,2,0,2

    Relabeling by finishing position gives:

        1,3,3,2,3

    Reading backwards gives:

        3,2,3,3,1

    Canonical relabeling gives:

        1,2,1,1,3

    The expected canonical word is 12113.

    This example checks that:
      - the backward scan stops at the correct position;
      - repeated labels do not terminate the scan;
      - tied completion rounds are handled consistently;
      - the canonical relabeling is applied to the
        backward word.
    """

    print()
    print("=" * 70)
    print("TEST 2: TARGETED EDGE CASE")
    print("=" * 70)

    k = 3

    discoveries = [
        0, 1, 2, 0, 2, 1, 2, 2, 0, 2
    ]

    completion_round = [8, 5, 8]

    finishing_pos = finishing_positions(completion_round)

    (
        relabeled,
        backwards_word,
        tail_word,
        encoded
    ) = construct_Rn(
        discoveries,
        finishing_pos,
        k
    )

    expected_finishing_positions = {
        0: 2,
        1: 1,
        2: 3
    }

    expected_tail = [1, 3, 3, 2, 3]

    expected_backward = [3, 2, 3, 3, 1]

    expected_encoding = [1, 2, 1, 1, 3]

    print()
    print("Original discovery sequence:")
    print(discoveries)

    print()
    print("Completion rounds:")
    print(completion_round)

    print()
    print("Finishing positions:")
    print(finishing_pos)

    print()
    print("Relabeled discovery sequence:")
    print(relabeled)

    print()
    print("Extracted chronological tail:")
    print(tail_word)

    print()
    print("Expected chronological tail:")
    print(expected_tail)

    print()
    print("Backward scan word:")
    print(backwards_word)

    print()
    print("Expected backward scan word:")
    print(expected_backward)

    print()
    print("Canonical encoding:")
    print(encoded)

    print()
    print("Expected canonical encoding:")
    print(expected_encoding)

    # These assertions check the actual values,
    # not merely the structural properties.

    assert finishing_pos == expected_finishing_positions, (
        "Incorrect finishing positions"
    )

    assert tail_word == expected_tail, (
        "Incorrect tail extraction"
    )

    assert backwards_word == expected_backward, (
        "Incorrect backward scan"
    )

    assert encoded == expected_encoding, (
        "Incorrect canonical encoding"
    )

    print()
    print("EDGE-CASE TEST: PASS")


# ============================================================
# MAIN
# ============================================================

def main():

    print()
    print("=" * 70)
    print("VALIDATION OF THE CANONICAL TAIL ENCODING R_n")
    print("=" * 70)

    test_random_race()

    test_edge_case()

    print()
    print("=" * 70)
    print("ALL VALIDATION TESTS PASSED")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()

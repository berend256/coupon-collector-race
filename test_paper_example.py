#!/usr/bin/env python3
"""Check the canonical encoding in Example 4 of the accompanying paper.

The paper studies the tail of a coupon-collector race: the discoveries from
(and including) the winner's final discovery through the last finisher's
final discovery. For this example, the tail has already been identified.

To obtain its canonical encoding R_n, we:
  1. Retain the players' labels in chronological discovery order.
  2. Reverse that list, so the last discovery comes first.
  3. Relabel players by their order of first appearance in the reversed list.

In Example 4, players are numbered by finishing order (1 is the winner,
3 is the last finisher). Their first appearances in the reversed tail are
therefore 3, 2, 1. For k=3, canonical relabeling is simply i -> k+1-i.

This is a small, deterministic check of the reversal and relabeling only.
It does NOT simulate a race, locate its tail, or test the limit theorem.
No random seed or external packages are needed.

Expected canonical word: 112213.
"""

# Example 4: three players, with labels already assigned by finishing order.
K = 3
TAIL = [1, 3, 2, 2, 3, 3]
EXPECTED = "112213"


def main():
    """Print each transformation and check the result against the paper."""
    print("\nWorked example from the paper (Example 4)")
    print("-" * 40)
    print("Tail (chronological discovery order):")
    print(TAIL)

    # The paper defines the encoding by reading the tail backwards.
    reversed_tail = list(reversed(TAIL))
    print("\nReversed tail:")
    print(reversed_tail)

    # In this example, finishing-order labels are 1, 2, 3, and their
    # first appearances in the reversed tail are 3, 2, 1. Thus replacing
    # each x by K+1-x gives the canonical first-appearance labels 1, 2, 3.
    encoded = [K + 1 - x for x in reversed_tail]
    encoded_string = "".join(str(x) for x in encoded)
    print("\nEncoded word R_n:")
    print(encoded)
    print("\nAs a string:")
    print(encoded_string)
    print("\nExpected result:")
    print(EXPECTED)

    # Compare the complete word, not merely its length or symbol counts.
    # A mismatch causes a nonzero exit status, useful for automated tests.
    if encoded_string == EXPECTED:
        print("\nPASS")
    else:
        print("\nFAIL")
        raise SystemExit(1)


if __name__ == "__main__":
    main()

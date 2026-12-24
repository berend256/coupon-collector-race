# The Coupon Collectors' Race

This repository contains Python programs accompanying the research paper
"The Coupon Collectors' Race".

The paper studies races between independent coupon collectors, with
particular emphasis on the margins between finishing times and the
canonical encoding of the final portion of the race.

## Programs

### test_paper_example.py

Checks the worked example presented in the paper.

### validate_encoding.py

Tests the construction of the canonical encoding using simulated
coupon-collector races and specially constructed examples.

### tail_encoding.py

Numerically investigates the limiting distribution of the canonical
encoding of the race tail.

## Running the programs

The programs can be run individually using Python 3:

    python3 test_paper_example.py
    python3 validate_encoding.py
    python3 tail_encoding.py

## Purpose

The programs provide computational illustrations and checks of
constructions and results discussed in the paper. They are not
substitutes for the mathematical proofs.

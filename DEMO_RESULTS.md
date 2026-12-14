# Part 3 Demo Results

Route 1: two programs written in GoalLine-16 and executed in MARS LE.

## Demo 1: scoring loop

Input: none.

Program: `GoalLine16_demo.asm`.

What it does: starts with 5, adds the current value to a total, decreases the counter, checks for zero, and repeats until the match ends.

Expected result: `15`.

Actual result in MARS LE: `15`.

## Demo 2: save, fetch, and switch

Input: none.

Program: `GoalLine16_memory_demo.asm`.

What it does: saves 21 to field memory, fetches it back, XORs it with 7 using `SWITCH`, and shows the result.

Expected result: `18`, because `21 XOR 7 = 18`.

Actual result in MARS LE: `18`.

## Automated test result

The standalone reference implementation passed 20 unit tests and 10 fixture tests. The tests cover normal behavior, arithmetic wraparound, memory, input/output, labels, branches, metadata, invalid encodings, invalid source, and runtime errors.

---
title: "GoalLine-16 Final Project Part 3"
author: "Jaineel Sanghvi"
geometry: margin=1in
fontsize: 10pt
mainfont: "Times New Roman"
---

# 1. Project Goal and Completion

GoalLine-16 is a soccer-themed 16-bit assembly language. The project began as a language specification and was completed as a working implementation for MARS LE. The goal was to make the connection between readable assembly instructions and machine execution clear. Soccer names make the instruction set easier to remember: `PASS` combines values, `TACKLE` subtracts, `SWITCH` performs XOR, `SHOW` writes to the scoreboard, and `WHISTLE` ends the match.

The completed project has two layers. The MARS LE adapter lets the language run inside the instructor-provided simulator. A standalone Python reference interpreter provides repeatable tests and a command-line way to verify the language rules. Both layers use the same instruction meanings, although MARS LE uses its own 32-bit instruction carrier internally.

The finished implementation includes all 16 approved core instructions: `IDLE`, `PASS`, `TACKLE`, `MARK`, `LINK`, `SWITCH`, `BLOCK`, `SCOREI`, `FETCH`, `SAVE`, `CHECK`, `RUN`, `RECEIVE`, `SHOW`, `WHISTLE`, and `RETURN`. It also includes two MARS programs, a compiled JAR, Java source, build instructions, tests, and a progress report.

The two demonstrations use Route 1. The first program calculates a five-step scoring total with a loop and conditional branch. The second program saves a value to memory, fetches it, applies bitwise logic, and shows the result. Both programs were tested with no external input, and both produced the expected result in MARS LE.

\newpage

# 2. Design and Implementation

GoalLine-16 uses eight player registers, `R0` through `R7`. `R0` is hardwired to zero, like a goalkeeper who always holds the zero jersey. The machine uses 16-bit values, so arithmetic wraps modulo 65,536. Memory contains 4,096 words, and the program counter identifies instruction-word addresses. The language has no hidden flags; `CHECK` compares two registers directly.

The instruction categories are arithmetic, logic, memory, control flow, and input/output. `PASS`, `TACKLE`, and `SCOREI` manipulate values. `MARK`, `LINK`, `SWITCH`, and `BLOCK` perform bitwise operations. `SAVE` and `FETCH` provide memory access. `CHECK`, `RUN`, and `RETURN` control execution. `RECEIVE` reads a referee value, and `SHOW` records a scoreboard value.

MARS LE provides a `CustomAssembly` extension point. `GoalLine16.java` extends that class and populates MARS with `BasicInstruction` objects. Each object defines example syntax, an operation mask, and simulation code. When the user selects GoalLine-16 from the Language menu, MARS loads the instructions from `GoalLine16.jar`.

MARS requires MIPS-style register names, so the adapter maps GoalLine registers to the first eight MIPS registers: `R0` is `$zero`, `R1` is `$at`, `R2` is `$v0`, `R3` is `$v1`, and `R4` through `R7` are `$a0` through `$a3`. This mapping is documented in the project so the difference is clear when a program is opened in MARS.

The approved language uses 16-bit instruction words, while MARS internally represents instructions as 32-bit words. The adapter uses unique 32-bit carrier encodings but preserves the approved GoalLine operations and 16-bit arithmetic behavior. This is a deliberate integration decision rather than a change to the language semantics.

\newpage

# 3. Testing and Verification

Testing was designed around observable requirements from the specification. The unit tests call the standalone assembler and interpreter directly, while fixture tests run complete source files and compare their output or exact error messages. This makes the results repeatable instead of relying only on a manual MARS demonstration.

Normal cases test all instruction categories, labels, loops, branches, memory, input, output ports, metadata, and the `RETURN` convention. Edge cases test the hardwired zero register, unsigned wraparound, immediate limits, hexadecimal values, negative memory offsets, uninitialized memory, branch boundaries, and optional zero operands.

Invalid-input tests check unknown mnemonics, invalid registers, duplicate labels, undefined labels, bad metadata, malformed memory operands, invalid ports, non-ASCII source, and out-of-range branches. Runtime tests check empty input, unsupported input ports, invalid instruction encodings, step limits, and execution that runs past the end of a program.

The final standalone verification passed 20 unit tests and 10 fixture tests. The two MARS demonstrations also produced the expected outputs. The commands used for repeatable verification are:

```text
python3 -m unittest discover -s tests -v
python3 goalline.py test fixture_tests
```

The results are included in `DEMO_RESULTS.md`. The MARS source, compiled JAR, demos, and build instructions are included in the `MARS-LE#` folder. These files give another person enough information to inspect the implementation and reproduce the tests.

\newpage

# 4. Two Demonstrations

## Demo 1: scoring loop

The first program demonstrates a nontrivial loop. It loads 5 into a counter and 0 into a total. `PASS` adds the counter to the total. `SCOREI` decreases the counter by 1. `CHECK` tests whether the counter reached zero; if not, `RUN` jumps back to the `goal` label. When the loop finishes, `SHOW` prints the total and `WHISTLE` ends the program.

```text
scorei $at,$zero,5
scorei $v0,$zero,0
goal: pass $v0,$v0,$at
scorei $at,$at,-1
check $at,$zero,done
run goal
done: show $v0,0
whistle
```

Input: none. Expected result: `15`. Actual result in MARS LE: `15`. This confirms register updates, signed immediates, labels, conditional branching, jumping, output, and termination.

## Demo 2: save, fetch, and switch

The second program demonstrates memory and logic. It loads 21, saves it to field memory at offset 10, fetches the same value, loads 7, and applies `SWITCH`. `SWITCH` is GoalLine-16's XOR instruction, so the result is `21 XOR 7 = 18`. `SHOW` prints 18 and `WHISTLE` ends the program.

```text
scorei $at,$zero,21
save $at,10($zero)
fetch $v0,10($zero)
scorei $v1,$zero,7
switch $a0,$v0,$v1
show $a0,0
whistle
```

Input: none. Expected result: `18`. Actual result in MARS LE: `18`. This confirms memory addressing, retrieval, bitwise logic, output, and termination working together.

\newpage

# 5. Lessons, Limitations, and Future Work

The main lesson was that an instruction set is not complete until its syntax, encoding, execution behavior, errors, examples, and tests agree with one another. Small differences between an assembler's operand-mask rules and the written syntax caused real errors during MARS integration. Fixing those errors required reading the MARS extension code, checking how operands are inserted into masks, rebuilding the JAR, and rerunning the demo.

A second lesson was that a custom language needs a clear boundary between language semantics and host-platform constraints. GoalLine-16 is defined as a 16-bit language, but MARS LE is a MIPS simulator with 32-bit instruction carriers and MIPS register names. Documenting the register mapping and carrier encoding made the implementation understandable without silently changing the language design.

The main limitations are that MARS examples use MIPS register spellings instead of the friendlier `R0` and `R1` names, and that `TEAM` and `PLAYER` metadata is documented in the specification but is not an executable MARS instruction feature. `RECEIVE` uses MARS's normal interactive integer input rather than the standalone interpreter's queued-input interface. A future version could add a GoalLine-specific editor syntax and an automated MARS regression harness.

Contributor: Jaineel Sanghvi. Contribution: designed the soccer theme and GoalLine-16 specification, selected the instruction set and encodings, prepared the demonstrations, and tested the MARS implementation. Lesson learned: host simulator rules must be checked against the custom assembler's actual operand handling. Future improvement: add a GoalLine-specific editor syntax and automated MARS regression tests.

Outside sources and collaboration: the MARS LE `CustomAssembly` examples and extension framework included with the instructor-provided MARS LE distribution were used as implementation references. AI assistance was used during language design, implementation, debugging, testing, and preparation of the project materials.

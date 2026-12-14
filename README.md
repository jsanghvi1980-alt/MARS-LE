# GoalLine-16 Assembly — Final Project

GoalLine-16 is a soccer-themed 16-bit assembly language implemented in two ways: as a Python reference assembler/interpreter and as a custom instruction extension for MARS LE. The project supports arithmetic, logic, memory, control flow, I/O, Premier League team/player metadata, and fixed binary encodings.

## Run

```bash
python3 goalline.py asm examples/score.gl -o score.hex
python3 goalline.py run examples/score.gl
python3 goalline.py run examples/input.gl --input 7,9
python3 goalline.py test fixture_tests
python3 -m unittest discover -s tests -v
```

The simulator prints values written to output port `0` as a space-separated list.

## MARS LE demonstration

1. Open `Mars.jar` from the MARS LE project.
2. Select the GoalLine-16 custom language.
3. Open `GoalLine16_demo1_scoring_loop.asm` or `GoalLine16_demo2_memory_logic.asm`.
4. Assemble and run the program.

The two MARS demonstrations produce `15` and `18`. See `DEMO_RESULTS.md` for the expected and actual results.

## Files

- `SPEC.md` — approved Module 1 specification and encoding table
- `goalline.py` — reference assembler, interpreter, CLI, and fixture-test runner
- `examples/` — Module 1 examples plus the set-play example
- `tests/test_goalline.py` — automated unit tests
- `fixture_tests/` — `.gl`, `.in`, and `.expect` command-line fixtures
- `GoalLine16.java` and `GoalLine16.jar` — MARS LE custom-language implementation
- `GoalLine16_demo1_scoring_loop.asm` and `GoalLine16_demo2_memory_logic.asm` — Part 3 demos
- `TEST_RESULTS.md` — results from 20 unit tests and 10 fixture tests
- `DEMO_RESULTS.md` — expected and actual results for both demonstrations
- `GoalLine16_Part3_Report.pdf` — five-page final report
- `DEMO_VIDEO_SCRIPT.md` — short presentation script
- `PROGRESS.md` — implementation progress and design decisions

The MARS LE custom-language examples and extension framework were used as implementation references. AI assistance was used during language design, implementation, debugging, testing, and preparation of project materials; this is disclosed in the report.

## Command interface

```text
python3 goalline.py asm prog.gl -o prog.hex
python3 goalline.py run prog.gl --input 7,9 --max-steps 100000
python3 goalline.py test fixture_tests
```

`asm` writes one uppercase four-digit hexadecimal word per line. `run` prints only values sent to port 0. A fixture's `.expect` file contains either the expected output, `words: HEX HEX ...`, or `error: exact error text`.

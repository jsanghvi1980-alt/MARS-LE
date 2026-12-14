# GoalLine-16 Module 2 Progress Report

## Proof-of-concept demonstration

Run:

```bash
python3 goalline.py run examples/score.gl
```

Output:

```text
15
```

This demonstrates assembly, label resolution, arithmetic, a loop, a conditional branch, scoreboard output, and `WHISTLE` termination. The other Module 1 examples also run successfully:

| Program | Output |
|---|---|
| `score.gl` | `15` |
| `press.gl` | `3 2 1` |
| `scoreboard.gl` | `18` |
| `premier_league.gl` | `1` |
| `set_play.gl` | `8` |

## Completed

- Implemented all 16 approved GoalLine-16 opcodes.
- Implemented 16-bit registers, hardwired `R0`, 12-bit program counter, 4096-word shared memory, and modulo arithmetic.
- Implemented R, I, J, and IO binary encodings.
- Implemented labels, PC-relative `CHECK`, `RUN`, optional zero operands, decimal/hex numbers, comments, and memory operands.
- Implemented Premier League `TEAM`/`PLAYER` metadata validation.
- Implemented port 0 output, port 1 input, unsupported-input-port handling, and empty-input errors.
- Implemented invalid instruction-word checks for reserved zero fields.
- Implemented the 100,000-instruction limit and running-off-the-end behavior.
- Added a command-line assembler, interpreter, and fixture-test runner.
- Added 20 focused unit tests plus 10 command-line fixture tests, including invalid input and runtime errors.
- Ran every Module 1 example and recorded its expected output.

## Blocked

- No implementation blockers remain for the approved Module 1 specification.
- The implementation is a Python reference interpreter rather than a MARS LE extension because the approved specification permits an assembler/interpreter/simulator.

## Remaining / future work

- Replace the author/course placeholders in the Module 1 specification before submission.
- Add optional debugging features such as register tracing and single-step execution.
- Add more fixture files for every row of the Module 1 test table if a full conformance suite is desired.
- Package the project as a zip file if the course submission system requires one.

## Design decisions and deviations

- The approved `SHOW` instruction records output on every valid port; the CLI prints only port 0, matching the specification.
- The interpreter loads the assembled words into shared memory, so running past the program executes zero-filled `IDLE` words until the step limit, matching the specification.
- The Python exception class is internal; user-visible errors use the exact required messages from Module 1.

## Collaboration acknowledgement

This implementation was developed with AI assistance. The final submission should include the required course/syllabus acknowledgement and identify the human author and course.

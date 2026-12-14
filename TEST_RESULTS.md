# GoalLine-16 Test Results

Commands run:

```bash
python3 -m unittest discover -s tests -v
python3 goalline.py test fixture_tests
```

Result: **20 unit tests passed and 10 fixture tests passed.**

| Fixture | Expected result |
|---|---|
| `01_score.gl` | Output `15` |
| `02_input.gl` | Output `16` using the fixture input |
| `03_words.gl` | Encoded word `1298` |
| `04_metadata.gl` | Output `0` |
| `05_memory.gl` | Output `21` |
| `06_bad_opcode.gl` | Error: unknown mnemonic `JUMP` |
| `07_bad_immediate.gl` | Error: immediate out of range for `imm6` |
| `08_empty_input.gl` | Error: input queue is empty |
| `09_bad_port.gl` | Error: unsupported input port |
| `10_bad_word.gl` | Error: zero-operand instruction requires zero address |

The tests cover normal behavior and edge cases including arithmetic, memory, labels, metadata, invalid source, invalid encodings, input errors, and runtime errors.

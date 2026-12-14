# GoalLine-16 Assembly Language Specification

## 1. Goals and machine model

GoalLine-16 is a soccer-themed language designed to make instruction encoding visible to beginners while still supporting useful programs. Its goals are a small orthogonal instruction set, fixed-width decoding, readable source syntax, and deterministic simulation. A program models players moving values around a soccer field, updating a scoreboard, and reacting to game conditions.

- Word size: 16 bits; all register and memory values are unsigned modulo 65,536.
- Registers: eight player registers `R0`–`R7`. `R0` is the goalkeeper's fixed zero jersey: it always reads as zero and writes to it are ignored. The other registers can hold scores, player numbers, coordinates, or counters.
- Program counter (`PC`): 12 bits, counts 16-bit play instructions, and wraps modulo 4096.
- Memory: 4096 words at addresses `0x000`–`0xFFF`, representing a shared field notebook and scoreboard memory. Code and data share memory. Uninitialized memory reads as zero.
- I/O: ports are 9-bit numbers. Port 0 is the stadium scoreboard output; port 1 is the referee/input queue. Other ports are simulator-defined.
- Execution: fetch, decode, execute, and advance to the next play unless an instruction changes `PC`. Execution stops at `WHISTLE` or a simulator error.
- Flags: GoalLine-16 has no hidden condition-code register. `CHECK` compares player registers directly. Every arithmetic result is modulo 2^16.

## 2. Source syntax

Source is ASCII text, one statement per line. Whitespace is insignificant. A `#` begins a comment. Labels end in `:` and may contain letters, digits, and `_`, but must begin with a letter or `_`. Mnemonics, directives, and registers are case-insensitive.

```asm
label:  PASS R1, R2, R3      # destination, source, source
        SCOREI R1, R1, -1    # signed six-bit immediate
```

GoalLine-16 also supports optional Premier League match metadata. These declarations do not emit instruction words; they make a source file readable and let the assembler validate team/player identifiers:

```asm
TEAM Liverpool
PLAYER Salah, 11
PLAYER VanDijk, 4
```

The initial built-in team names are `Arsenal`, `Chelsea`, `Liverpool`, `ManchesterCity`, `ManchesterUnited`, `Tottenham`, `Newcastle`, `AstonVilla`, `WestHam`, `Everton`, `Brighton`, `Fulham`, `Brentford`, `CrystalPalace`, `Wolves`, `NottinghamForest`, `Bournemouth`, `Leicester`, `Southampton`, and `Ipswich`. The initial player-name examples are `Saka`, `Salah`, `Haaland`, `Son`, `Palmer`, `Rice`, `VanDijk`, and `Ødegaard`; a `PLAYER` declaration may also introduce another name with a numeric player ID from 0 through 255. Names are identifiers, not claims about current club rosters, and can be updated in later language versions.

Numbers may be decimal (`42`) or hexadecimal (`0x2A`). Register names must be `R0` through `R7`. Labels resolve to instruction addresses, not byte addresses.

Immediate values are signed two's-complement unless stated otherwise. Out-of-range immediates are assembler errors; there is no silent truncation.

## 3. Binary formats

Every instruction is exactly one 16-bit word. Bit 15 is the most significant bit.

| Format | Bits | Meaning |
|---|---|---|
| R | `oooo ddd sss ttt` | opcode, destination, source 1, source 2; low 3 bits must be zero |
| I | `oooo aaa bbb iiiiii` | opcode, two 3-bit register fields, signed 6-bit immediate |
| J | `oooo aaaaaaaaaaaa` | opcode and unsigned 12-bit address |
| IO | `oooo ddd aaaaaaaaa` | opcode, register, unsigned 9-bit port |

The first four bits (`oooo`) are the opcode. Since each opcode has one unique format, no valid instruction encoding is ambiguous.

## 4. Instruction set

`PC` normally advances by one after execution. `R0` remains zero after every instruction.

| Mnemonic / syntax | Format and encoding | Semantics and side effects |
|---|---|---|
| `IDLE` | J: `0x0 | addr`; addr must be 0 | A player waits. `PC ← PC+1`. |
| `PASS rd, rs, rt` | R: `0x1 d s t 000` | Combine two player values: `rd ← rs + rt (mod 2^16)`. |
| `TACKLE rd, rs, rt` | R: `0x2 d s t 000` | Subtract one value from another: `rd ← rs - rt (mod 2^16)`. |
| `MARK rd, rs, rt` | R: `0x3 d s t 000` | Bitwise defensive mask: `rd ← rs & rt`. |
| `LINK rd, rs, rt` | R: `0x4 d s t 000` | Bitwise connection: `rd ← rs | rt`. |
| `SWITCH rd, rs, rt` | R: `0x5 d s t 000` | Change possession bits: `rd ← rs ^ rt`. |
| `BLOCK rd, rs` | R: `0x6 d s 000 000` | Invert a defensive pattern: `rd ← ~rs` (16-bit complement). |
| `SCOREI rd, rs, imm6` | I: `0x7 d s imm6` | Add a signed immediate, commonly updating a score or clock: `rd ← rs + sign_extend(imm6)`. |
| `FETCH rd, [rs+off6]` | I: `0x8 d s off6` | Read a field/scoreboard word: `rd ← memory[(rs+sign_extend(off6)) & 0xFFF]`. |
| `SAVE rs, [rb+off6]` | I: `0x9 rs rb off6` | Save a player value: `memory[(rb+sign_extend(off6)) & 0xFFF] ← rs`. |
| `CHECK rs, rt, off6` | I: `0xA rs rt off6` | If the two player values match, follow the matching play: `PC ← PC+1+sign_extend(off6)`; otherwise `PC ← PC+1`. |
| `RUN addr12` | J: `0xB addr` | Run to a play label: `PC ← addr`. |
| `RECEIVE rd, port9` | IO: `0xC d port` | Receive a referee/event value into `rd`. Empty input is a simulator error. |
| `SHOW rs, port9` | IO: `0xD s port` | Show a player value on the selected scoreboard port. |
| `WHISTLE` | J: `0xE 000` | End the match successfully. Nonzero address is invalid. |
| `RETURN` | J: `0xF 000` | `PC ← R7`; returns from a set play after `R7` holds a return address. |

For a set-play call, use `SCOREI R7, R0, ...` plus a manually arranged return address; Module 1 intentionally omits a dedicated `CALL`. `RETURN` is included to demonstrate a reserved control-flow encoding, but a program may use it only after placing a valid return address in `R7`.

## 5. Assembler and simulator errors

Errors must identify the source line when applicable. Required messages include:

| Invalid program | Required error text |
|---|---|
| Unknown mnemonic | `line N: unknown mnemonic 'X'` |
| Unknown register | `line N: invalid register 'RX'` |
| Duplicate label | `line N: duplicate label 'name'` |
| Undefined label | `line N: undefined label 'name'` |
| Immediate outside -32..31 | `line N: immediate out of range for imm6` |
| Address outside 0..4095 | `line N: address out of range for addr12` |
| Wrong operand count | `line N: wrong number of operands` |
| Invalid `TEAM` or `PLAYER` declaration | `line N: invalid soccer metadata declaration` |
| Misaligned/invalid memory syntax | `line N: expected [Rb+off6]` |
| `IDLE`/`WHISTLE`/`RETURN` with nonzero field | `line N: zero-operand instruction requires zero address` |
| Input port with no queued value | `runtime: input queue is empty` |
| Step limit exceeded | `runtime: step limit exceeded` |

## 6. Example programs

### Example A: score five goals

```asm
        SCOREI R1, R0, 5
        SCOREI R2, R0, 0
goal:   PASS   R2, R2, R1
        SCOREI R1, R1, -1
        CHECK  R1, R0, done
        RUN    goal
done:   SHOW   R2, 0
        WHISTLE
```

Expected output: `15`.

### Example B: press until halftime

```asm
        SCOREI R1, R0, 3
again:  SHOW   R1, 0
        SCOREI R1, R1, -1
        CHECK  R1, R0, finish
        RUN    again
finish: WHISTLE
```

Expected output: `3 2 1`.

### Example C: save and read the scoreboard

```asm
        SCOREI R1, R0, 21
        SAVE   R1, [R0+10]
        FETCH  R2, [R0+10]
        SCOREI R3, R0, 7
        SWITCH R4, R2, R3
        SHOW   R4, 0
        WHISTLE
```

Expected output: `18`.

### Example D: Premier League match metadata

```asm
TEAM Liverpool
PLAYER Salah, 11
PLAYER VanDijk, 4
        SCOREI R1, R0, 1       # Liverpool score once
        SHOW   R1, 0
        WHISTLE
```

Expected output: `1`. The team and player declarations are metadata; the executable scoreboard operation still uses ordinary GoalLine-16 instructions.

## 7. Test plan

The included tests check representative encodings, arithmetic overflow, the hardwired zero register, branch behavior, memory round trips, I/O, and assembler rejection of malformed programs. They are intentionally written before treating the reference implementation as complete: each test states an observable language requirement.

## 8. Acknowledgements

This specification and reference implementation are original work for this project. Any human or AI collaborator should be listed here before submission, following the course syllabus and academic-integrity policy.

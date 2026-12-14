#!/usr/bin/env python3
"""GoalLine-16 assembler, interpreter, and fixture-test runner."""
from __future__ import annotations
import argparse
import re
import sys
from pathlib import Path

OPS = {
    "IDLE": 0x0, "PASS": 0x1, "TACKLE": 0x2, "MARK": 0x3,
    "LINK": 0x4, "SWITCH": 0x5, "BLOCK": 0x6, "SCOREI": 0x7,
    "FETCH": 0x8, "SAVE": 0x9, "CHECK": 0xA, "RUN": 0xB,
    "RECEIVE": 0xC, "SHOW": 0xD, "WHISTLE": 0xE, "RETURN": 0xF,
}
R_OPS = {"PASS", "TACKLE", "MARK", "LINK", "SWITCH"}
ZERO_OPS = {"IDLE", "WHISTLE", "RETURN"}
TEAMS = {
    "ARSENAL", "CHELSEA", "LIVERPOOL", "MANCHESTERCITY", "MANCHESTERUNITED",
    "TOTTENHAM", "NEWCASTLE", "ASTONVILLA", "WESTHAM", "EVERTON", "BRIGHTON",
    "FULHAM", "BRENTFORD", "CRYSTALPALACE", "WOLVES", "NOTTINGHAMFOREST",
    "BOURNEMOUTH", "LEICESTER", "SOUTHAMPTON", "IPSWICH",
}
REGEX = re.compile(r"^R([0-7])$", re.I)
LABEL_REGEX = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
PLAYER_REGEX = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class GoalLineError(Exception):
    """An assembler or simulator error with the required user-facing text."""


def fail(message: str) -> None:
    raise GoalLineError(message)


def parse_number(token: str, labels: dict[str, int] | None, line: int) -> int:
    try:
        return int(token, 0)
    except ValueError:
        if labels is not None and token in labels:
            return labels[token]
        fail(f"line {line}: undefined label '{token}'")


def parse_register(token: str, line: int) -> int:
    match = REGEX.fullmatch(token)
    if not match:
        fail(f"line {line}: invalid register '{token}'")
    return int(match.group(1))


def parse_signed6(token: str, labels: dict[str, int], line: int, *, branch=False) -> int:
    value = parse_number(token, labels, line)
    if not -32 <= value <= 31:
        fail(f"line {line}: {'branch target' if branch else 'immediate'} out of range for off6" if branch else f"line {line}: immediate out of range for imm6")
    return value & 0x3F


def check_ascii(source: str) -> None:
    for line_number, line in enumerate(source.splitlines(), 1):
        if any(ord(char) > 127 for char in line):
            fail(f"line {line_number}: non-ASCII character in source")


def tokenize(source: str):
    check_ascii(source)
    rows: list[tuple[int, str]] = []
    labels: dict[str, int] = {}
    player_names: set[str] = set()
    team_seen = False
    pc = 0

    for line_number, raw in enumerate(source.splitlines(), 1):
        statement = raw.split("#", 1)[0].strip()
        if not statement:
            continue

        pieces = re.split(r"[\s,]+", statement)
        directive = pieces[0].upper()
        if directive == "TEAM":
            if team_seen or len(pieces) != 2 or pieces[1].upper() not in TEAMS:
                fail(f"line {line_number}: invalid soccer metadata declaration")
            team_seen = True
            continue
        if directive == "PLAYER":
            if len(pieces) != 3 or not PLAYER_REGEX.fullmatch(pieces[1]):
                fail(f"line {line_number}: invalid soccer metadata declaration")
            key = pieces[1].upper()
            try:
                player_id = int(pieces[2], 0)
            except ValueError:
                player_id = -1
            if key in player_names or not 0 <= player_id <= 255:
                fail(f"line {line_number}: invalid soccer metadata declaration")
            player_names.add(key)
            continue

        if ":" in statement:
            label, remainder = statement.split(":", 1)
            label = label.strip()
            if not LABEL_REGEX.fullmatch(label):
                fail(f"line {line_number}: invalid label '{label}'")
            if label in labels:
                fail(f"line {line_number}: duplicate label '{label}'")
            labels[label] = pc
            statement = remainder.strip()
            if not statement:
                continue

        rows.append((line_number, statement))
        pc += 1
    return rows, labels


def parse_memory_operand(token: str, labels: dict[str, int], line: int) -> tuple[int, int]:
    match = re.fullmatch(r"\[R([0-7])(?:([+-])(.+))?\]", token, re.I)
    if not match:
        fail(f"line {line}: expected [Rb+off6]")
    base = int(match.group(1))
    if match.group(2) is None:
        return base, 0
    raw_offset = match.group(3)
    if match.group(2) == "-":
        raw_offset = "-" + raw_offset
    value = parse_number(raw_offset, labels, line)
    if not -32 <= value <= 31:
        fail(f"line {line}: offset out of range for off6")
    return base, value & 0x3F


def assemble(source: str) -> tuple[list[int], dict[str, int]]:
    rows, labels = tokenize(source)
    if len(rows) > 4096:
        fail("program exceeds 4096-word memory")
    words: list[int] = []
    for pc, (line, statement) in enumerate(rows):
        parts = re.split(r"[\s,]+", statement)
        mnemonic = parts[0]
        op = mnemonic.upper()
        operands = parts[1:]
        if op not in OPS:
            fail(f"line {line}: unknown mnemonic '{mnemonic}'")
        opcode = OPS[op]

        if op in ZERO_OPS:
            if len(operands) > 1:
                fail(f"line {line}: wrong number of operands")
            if operands and parse_number(operands[0], labels, line) != 0:
                fail(f"line {line}: zero-operand instruction requires zero address")
            words.append(opcode << 12)
        elif op in R_OPS:
            if len(operands) != 3:
                fail(f"line {line}: wrong number of operands")
            d, s, t = (parse_register(x, line) for x in operands)
            words.append((opcode << 12) | (d << 9) | (s << 6) | (t << 3))
        elif op == "BLOCK":
            if len(operands) != 2:
                fail(f"line {line}: wrong number of operands")
            d, s = (parse_register(x, line) for x in operands)
            words.append((opcode << 12) | (d << 9) | (s << 6))
        elif op == "SCOREI":
            if len(operands) != 3:
                fail(f"line {line}: wrong number of operands")
            d, s = parse_register(operands[0], line), parse_register(operands[1], line)
            value = parse_number(operands[2], labels, line)
            if not -32 <= value <= 31:
                fail(f"line {line}: immediate out of range for imm6")
            words.append((opcode << 12) | (d << 9) | (s << 6) | (value & 0x3F))
        elif op in {"FETCH", "SAVE"}:
            if len(operands) != 2:
                fail(f"line {line}: wrong number of operands")
            first = parse_register(operands[0], line)
            base, offset = parse_memory_operand(operands[1], labels, line)
            words.append((opcode << 12) | (first << 9) | (base << 6) | offset)
        elif op == "CHECK":
            if len(operands) != 3:
                fail(f"line {line}: wrong number of operands")
            s, t = parse_register(operands[0], line), parse_register(operands[1], line)
            if operands[2] in labels:
                relative = labels[operands[2]] - (pc + 1)
                if not -32 <= relative <= 31:
                    fail(f"line {line}: branch target out of range for off6")
            else:
                relative = parse_number(operands[2], labels, line)
                if not -32 <= relative <= 31:
                    fail(f"line {line}: offset out of range for off6")
            words.append((opcode << 12) | (s << 9) | (t << 6) | (relative & 0x3F))
        elif op == "RUN":
            if len(operands) != 1:
                fail(f"line {line}: wrong number of operands")
            address = parse_number(operands[0], labels, line)
            if not 0 <= address <= 0xFFF:
                fail(f"line {line}: address out of range for addr12")
            words.append((opcode << 12) | address)
        elif op in {"RECEIVE", "SHOW"}:
            if len(operands) != 2:
                fail(f"line {line}: wrong number of operands")
            register = parse_register(operands[0], line)
            port = parse_number(operands[1], labels, line)
            if not 0 <= port <= 0x1FF:
                fail(f"line {line}: port out of range for port9")
            words.append((opcode << 12) | (register << 9) | port)
    return words, labels


def valid_encoding(word: int) -> bool:
    opcode = (word >> 12) & 0xF
    if opcode in R_OPS_CODES and word & 0x7:
        return False
    if opcode == OPS["BLOCK"] and word & 0x3F:
        return False
    if opcode in {OPS["IDLE"], OPS["WHISTLE"], OPS["RETURN"]} and word & 0xFFF:
        return False
    return True


R_OPS_CODES = {OPS[name] for name in R_OPS}


def run(words: list[int], inputs=None, max_steps: int = 100_000):
    if len(words) > 4096:
        fail("program exceeds 4096-word memory")
    memory = [0] * 4096
    memory[:len(words)] = [word & 0xFFFF for word in words]
    registers = [0] * 8
    inputs = list(inputs or [])
    outputs: list[tuple[int, int]] = []
    pc = 0
    steps = 0

    while steps < max_steps:
        word = memory[pc]
        if not valid_encoding(word):
            fail("runtime: invalid instruction encoding")
        opcode = (word >> 12) & 0xF
        d, s, t = (word >> 9) & 7, (word >> 6) & 7, (word >> 3) & 7
        raw6 = word & 0x3F
        offset = raw6 - 64 if raw6 & 0x20 else raw6
        port = word & 0x1FF
        next_pc = (pc + 1) & 0xFFF
        steps += 1

        if opcode == OPS["PASS"]:
            registers[d] = (registers[s] + registers[t]) & 0xFFFF
        elif opcode == OPS["TACKLE"]:
            registers[d] = (registers[s] - registers[t]) & 0xFFFF
        elif opcode == OPS["MARK"]:
            registers[d] = registers[s] & registers[t]
        elif opcode == OPS["LINK"]:
            registers[d] = registers[s] | registers[t]
        elif opcode == OPS["SWITCH"]:
            registers[d] = registers[s] ^ registers[t]
        elif opcode == OPS["BLOCK"]:
            registers[d] = (~registers[s]) & 0xFFFF
        elif opcode == OPS["SCOREI"]:
            registers[d] = (registers[s] + offset) & 0xFFFF
        elif opcode == OPS["FETCH"]:
            registers[d] = memory[(registers[s] + offset) & 0xFFF]
        elif opcode == OPS["SAVE"]:
            memory[(registers[s] + offset) & 0xFFF] = registers[d]
        elif opcode == OPS["CHECK"]:
            if registers[d] == registers[s]:
                next_pc = (pc + 1 + offset) & 0xFFF
        elif opcode == OPS["RUN"]:
            next_pc = word & 0xFFF
        elif opcode == OPS["RECEIVE"]:
            if port != 1:
                fail("runtime: unsupported input port")
            if not inputs:
                fail("runtime: input queue is empty")
            registers[d] = inputs.pop(0) & 0xFFFF
        elif opcode == OPS["SHOW"]:
            outputs.append((port, registers[d]))
        elif opcode == OPS["WHISTLE"]:
            return outputs, registers, memory, steps
        elif opcode == OPS["RETURN"]:
            next_pc = registers[7] & 0xFFF

        registers[0] = 0
        pc = next_pc
    fail("runtime: step limit exceeded")


def read_source(path: str) -> str:
    try:
        return Path(path).read_text(encoding="ascii")
    except UnicodeDecodeError:
        # Decode as UTF-8 only to let the assembler report the required line.
        return Path(path).read_text(encoding="utf-8")


def parse_input(value: str | None) -> list[int]:
    if not value:
        return []
    result = []
    for item in value.split(","):
        try:
            number_value = int(item.strip(), 0)
        except ValueError:
            fail("input: values must be integers")
        if not 0 <= number_value <= 0xFFFF:
            fail("input: values must be in 0..65535")
        result.append(number_value)
    return result


def command_assemble(args) -> int:
    words, _ = assemble(read_source(args.source))
    Path(args.output).write_text("".join(f"{word:04X}\n" for word in words), encoding="ascii")
    return 0


def command_run(args) -> int:
    words, _ = assemble(read_source(args.source))
    outputs, _, _, _ = run(words, parse_input(args.input), args.max_steps)
    print(" ".join(str(value) for port, value in outputs if port == 0))
    return 0


def expected_fixture(path: Path, source: str, input_values: list[int]) -> None:
    expected = path.read_text(encoding="ascii").strip()
    try:
        if expected.startswith("error: "):
            try:
                words, _ = assemble(source)
                run(words, input_values)
            except GoalLineError as error:
                actual = str(error)
            else:
                fail(f"fixture {path.name}: expected an error")
            if actual != expected[7:]:
                fail(f"fixture {path.name}: expected {expected[7:]!r}, got {actual!r}")
        elif expected.startswith("words: "):
            words, _ = assemble(source)
            actual = " ".join(f"{word:04X}" for word in words)
            if actual != expected[7:]:
                fail(f"fixture {path.name}: expected {expected[7:]!r}, got {actual!r}")
        else:
            words, _ = assemble(source)
            outputs, _, _, _ = run(words, input_values)
            actual = " ".join(str(value) for port, value in outputs if port == 0)
            if actual != expected:
                fail(f"fixture {path.name}: expected {expected!r}, got {actual!r}")
    except GoalLineError:
        raise


def command_test(args) -> int:
    directory = Path(args.directory)
    fixtures = sorted(directory.glob("*.gl"))
    if not fixtures:
        fail(f"test: no .gl fixtures in {directory}")
    passed = 0
    for source_path in fixtures:
        expect_path = source_path.with_suffix(".expect")
        if not expect_path.exists():
            fail(f"test: missing {expect_path.name}")
        input_path = source_path.with_suffix(".in")
        input_values = parse_input(input_path.read_text(encoding="ascii").strip()) if input_path.exists() else []
        expected_fixture(expect_path, source_path.read_text(encoding="utf-8"), input_values)
        passed += 1
    print(f"{passed} fixture tests passed")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="goalline.py")
    commands = parser.add_subparsers(dest="command", required=True)
    assemble_parser = commands.add_parser("asm", help="assemble source to uppercase hex words")
    assemble_parser.add_argument("source")
    assemble_parser.add_argument("-o", "--output", required=True)
    assemble_parser.set_defaults(function=command_assemble)
    run_parser = commands.add_parser("run", help="assemble and execute a program")
    run_parser.add_argument("source")
    run_parser.add_argument("--input")
    run_parser.add_argument("--max-steps", type=int, default=100_000)
    run_parser.set_defaults(function=command_run)
    test_parser = commands.add_parser("test", help="run .gl/.expect fixture tests")
    test_parser.add_argument("directory")
    test_parser.set_defaults(function=command_test)
    try:
        args = parser.parse_args(argv)
        return args.function(args)
    except GoalLineError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

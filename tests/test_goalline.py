import unittest
from pathlib import Path

from goalline import GoalLineError, assemble, run


def execute(source, inputs=None):
    words, _ = assemble(source)
    return [value for port, value in run(words, inputs or [])[0] if port == 0]


class GoalLineImplementationTests(unittest.TestCase):
    def test_example_a_score(self):
        source = Path("examples/score.gl").read_text(encoding="ascii")
        self.assertEqual(execute(source), [15])

    def test_example_b_press(self):
        source = Path("examples/press.gl").read_text(encoding="ascii")
        self.assertEqual(execute(source), [3, 2, 1])

    def test_example_c_memory_logic(self):
        source = Path("examples/scoreboard.gl").read_text(encoding="ascii")
        self.assertEqual(execute(source), [18])

    def test_example_d_metadata(self):
        source = Path("examples/premier_league.gl").read_text(encoding="ascii")
        self.assertEqual(execute(source), [1])

    def test_example_e_return(self):
        source = Path("examples/set_play.gl").read_text(encoding="ascii")
        self.assertEqual(execute(source), [8])

    def test_all_instruction_encodings(self):
        source = """IDLE
PASS R1,R2,R3
TACKLE R1,R2,R3
MARK R1,R2,R3
LINK R1,R2,R3
SWITCH R1,R2,R3
BLOCK R1,R2
SCOREI R1,R1,-1
FETCH R1,[R2+3]
SAVE R1,[R2-3]
CHECK R1,R2,1
RUN 2
RECEIVE R1,1
SHOW R1,0
WHISTLE
RETURN
"""
        words, _ = assemble(source)
        self.assertEqual(len(words), 16)
        self.assertEqual(words[1], 0x1298)
        self.assertEqual(words[7], 0x727F)
        self.assertEqual(words[14], 0xE000)

    def test_r0_is_hardwired_zero(self):
        self.assertEqual(execute("SCOREI R0,R0,5\nSHOW R0,0\nWHISTLE\n"), [0])

    def test_arithmetic_wraps_unsigned(self):
        source = "SCOREI R1,R0,-1\nSCOREI R2,R0,1\nPASS R3,R1,R2\nSHOW R1,0\nSHOW R3,0\nWHISTLE\n"
        self.assertEqual(execute(source), [65535, 0])

    def test_input_queue_and_unsupported_port(self):
        self.assertEqual(execute("RECEIVE R1,1\nSHOW R1,0\nWHISTLE\n", [7]), [7])
        with self.assertRaisesRegex(GoalLineError, "unsupported input port"):
            execute("RECEIVE R1,2\nWHISTLE\n", [7])

    def test_show_nonzero_port_is_not_printed(self):
        words, _ = assemble("SCOREI R1,R0,3\nSHOW R1,5\nSHOW R1,0\nWHISTLE\n")
        self.assertEqual(run(words)[0], [(5, 3), (0, 3)])

    def test_uninitialized_memory_is_zero(self):
        self.assertEqual(execute("FETCH R1,[R0+30]\nSHOW R1,0\nWHISTLE\n"), [0])

    def test_memory_offset_and_masking(self):
        source = "SCOREI R1,R0,-1\nSCOREI R2,R0,5\nSAVE R2,[R1+0]\nFETCH R3,[R1+0]\nSHOW R3,0\nWHISTLE\n"
        self.assertEqual(execute(source), [5])

    def test_branch_label_and_boundary(self):
        source = "top: IDLE\n" + "IDLE\n" * 30 + "CHECK R0,R0,top\n"
        words, _ = assemble(source)
        self.assertEqual(words[-1], 0xA020)

    def test_optional_zero_operands(self):
        self.assertEqual(assemble("WHISTLE 0\n")[0], [0xE000])
        with self.assertRaisesRegex(GoalLineError, "zero-operand instruction requires zero address"):
            assemble("WHISTLE 5\n")

    def test_metadata_duplicate_rules(self):
        with self.assertRaisesRegex(GoalLineError, "invalid soccer metadata declaration"):
            assemble("TEAM Arsenal\nTEAM Chelsea\nWHISTLE\n")
        with self.assertRaisesRegex(GoalLineError, "invalid soccer metadata declaration"):
            assemble("PLAYER Salah,7\nPLAYER salah,8\nWHISTLE\n")

    def test_non_ascii_is_rejected(self):
        with self.assertRaisesRegex(GoalLineError, "non-ASCII character in source"):
            assemble("PLAYER Ødegaard,8\nWHISTLE\n")

    def test_invalid_assembly_messages(self):
        cases = [
            ("JUMP R1\n", "unknown mnemonic 'JUMP'"),
            ("PASS R1,R2,R8\n", "invalid register 'R8'"),
            ("a: IDLE\na: WHISTLE\n", "duplicate label 'a'"),
            ("RUN nowhere\n", "undefined label 'nowhere'"),
            ("SCOREI R1,R0,32\n", "immediate out of range for imm6"),
            ("RUN 4096\n", "address out of range for addr12"),
            ("PASS R1,R2\n", "wrong number of operands"),
            ("FETCH R1,R2\n", r"expected \[Rb\+off6\]"),
            ("SHOW R1,512\n", "port out of range for port9"),
        ]
        for source, message in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(GoalLineError, message):
                    assemble(source)

    def test_runtime_empty_input(self):
        with self.assertRaisesRegex(GoalLineError, "input queue is empty"):
            execute("RECEIVE R1,1\nWHISTLE\n")

    def test_runtime_invalid_instruction_encoding(self):
        with self.assertRaisesRegex(GoalLineError, "invalid instruction encoding"):
            run([0xE001])

    def test_runtime_step_limit_and_fallthrough(self):
        with self.assertRaisesRegex(GoalLineError, "step limit exceeded"):
            run(assemble("loop: RUN loop\n")[0], max_steps=4)
        with self.assertRaisesRegex(GoalLineError, "step limit exceeded"):
            run(assemble("IDLE\n")[0], max_steps=4)


if __name__ == "__main__":
    unittest.main()

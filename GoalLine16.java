package mars.mips.instructions.customlangs;

import mars.*;
import mars.mips.hardware.*;
import mars.mips.instructions.*;
import mars.simulator.*;
import mars.util.*;

/**
 * GoalLine-16 implemented through the MARS LE CustomAssembly extension point.
 *
 * MARS stores instructions as 32-bit words, so this adapter uses a unique
 * 32-bit MIPS carrier encoding while preserving GoalLine-16 instruction
 * semantics. The first eight MIPS registers are the GoalLine player registers
 * R0-R7: $zero, $at, $v0, $v1, $a0, $a1, $a2, and $a3.
 */
public class GoalLine16 extends CustomAssembly {

    private static final int WORD_MASK = 0xFFFF;
    private static final int OFF6_MASK = 0x3F;
    private static final int MEM_WORDS = 4096;

    @Override
    public String getName() {
        return "GoalLine-16";
    }

    @Override
    public String getDescription() {
        return "Soccer-themed 16-bit custom assembly language";
    }

    private static int signed6(int value) {
        int result = value & OFF6_MASK;
        return (result & 0x20) == 0 ? result : result - 64;
    }

    private static int unsigned16(int value) {
        return value & WORD_MASK;
    }

    private static void writePlayer(int register, int value) {
        RegisterFile.updateRegister(register, unsigned16(value));
    }

    private static int player(int register) {
        return unsigned16(RegisterFile.getValue(register));
    }

    private static int fieldAddress(int wordAddress) {
        return Memory.dataSegmentBaseAddress + ((wordAddress & 0xFFF) << 2);
    }

    private static void validateOffset(int value, ProgramStatement statement)
            throws ProcessingException {
        if (value < -32 || value > 31) {
            throw new ProcessingException(statement, "off6 must be in -32..31");
        }
    }

    private static void validatePort(int value, ProgramStatement statement)
            throws ProcessingException {
        if (value < 0 || value > 511) {
            throw new ProcessingException(statement, "port9 must be in 0..511");
        }
    }

    private static void validateMemoryAddress(int value, ProgramStatement statement)
            throws ProcessingException {
        if (value < 0 || value >= MEM_WORDS) {
            throw new ProcessingException(statement, "GoalLine memory address out of range");
        }
    }

    private void addR(String example, String description, String mask,
            final int operation) {
        instructionList.add(new BasicInstruction(example, description,
                BasicInstructionFormat.R_FORMAT, mask,
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        int left = player(o[1]);
                        int right = player(o[2]);
                        int result;
                        switch (operation) {
                        case 1: result = left + right; break;       // PASS
                        case 2: result = left - right; break;       // TACKLE
                        case 3: result = left & right; break;       // MARK
                        case 4: result = left | right; break;       // LINK
                        default: result = left ^ right; break;      // SWITCH
                        }
                        writePlayer(o[0], result);
                    }
                }));
    }

    @Override
    protected void populate() {
        // The carrier opcodes 111111, 111110, ..., 110000 are reserved for
        // GoalLine-16 so they do not collide with ordinary MIPS instructions.
        addR("pass $t1,$t2,$t3", "PASS: add two player values",
                "111111 sssss ttttt fffff 00000 100000", 1);
        addR("tackle $t1,$t2,$t3", "TACKLE: subtract player values",
                "111111 sssss ttttt fffff 00000 100001", 2);
        addR("mark $t1,$t2,$t3", "MARK: bitwise AND",
                "111111 sssss ttttt fffff 00000 100010", 3);
        addR("link $t1,$t2,$t3", "LINK: bitwise OR",
                "111111 sssss ttttt fffff 00000 100011", 4);
        addR("switch $t1,$t2,$t3", "SWITCH: bitwise XOR",
                "111111 sssss ttttt fffff 00000 100100", 5);

        instructionList.add(new BasicInstruction("block $t1,$t2",
                "BLOCK: 16-bit bitwise NOT", BasicInstructionFormat.R_FORMAT,
                "111111 00000 sssss fffff 00000 100101",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        writePlayer(o[0], ~player(o[1]));
                    }
                }));

        instructionList.add(new BasicInstruction("scorei $t1,$t2,-1",
                "SCOREI: add a signed six-bit immediate",
                BasicInstructionFormat.I_FORMAT,
                "111110 sssss fffff tttttttttttttttt",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        int immediate = signed6(o[2]);
                        writePlayer(o[0], player(o[1]) + immediate);
                    }
                }));

        instructionList.add(new BasicInstruction("fetch $t1,10($t2)",
                "FETCH: read a GoalLine field word",
                BasicInstructionFormat.I_FORMAT,
                "111101 sssss fffff tttttttttttttttt",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        int offset = signed6(o[2]);
                        validateOffset(offset, statement);
                        int address = (player(o[1]) + offset) & 0xFFF;
                        try {
                            writePlayer(o[0], Globals.memory.getWord(fieldAddress(address)));
                        } catch (AddressErrorException e) {
                            throw new ProcessingException(statement, e);
                        }
                    }
                }));

        instructionList.add(new BasicInstruction("save $t1,10($t2)",
                "SAVE: write a GoalLine field word",
                BasicInstructionFormat.I_FORMAT,
                "111100 sssss fffff tttttttttttttttt",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        int offset = signed6(o[2]);
                        validateOffset(offset, statement);
                        int address = (player(o[1]) + offset) & 0xFFF;
                        try {
                            Globals.memory.setWord(fieldAddress(address), player(o[0]));
                        } catch (AddressErrorException e) {
                            throw new ProcessingException(statement, e);
                        }
                    }
                }));

        instructionList.add(new BasicInstruction("check $t1,$t2,label",
                "CHECK: branch when player values match",
                BasicInstructionFormat.I_BRANCH_FORMAT,
                "111011 fffff sssss tttttttttttttttt",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        if (player(o[0]) == player(o[1])) {
                            int offset = o[2];
                            validateOffset(offset, statement);
                            Globals.instructionSet.processBranch(offset);
                        }
                    }
                }));

        instructionList.add(new BasicInstruction("run label",
                "RUN: jump to a play label",
                BasicInstructionFormat.J_FORMAT,
                "111010 ffffffffffffffffffffffffff",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        Globals.instructionSet.processJump(
                                (RegisterFile.getProgramCounter() & 0xF0000000)
                                | (o[0] << 2));
                    }
                }));

        instructionList.add(new BasicInstruction("receive $t1,1",
                "RECEIVE: read a referee value from port 1",
                BasicInstructionFormat.I_FORMAT,
                "111001 00000 fffff ssssssssssssssss",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        validatePort(o[1], statement);
                        if (o[1] != 1) {
                            throw new ProcessingException(statement,
                                    "RECEIVE only supports port 1");
                        }
                        try {
                            writePlayer(o[0], SystemIO.readInteger(5));
                        } catch (NumberFormatException e) {
                            throw new ProcessingException(statement,
                                    "RECEIVE expected an integer");
                        }
                    }
                }));

        instructionList.add(new BasicInstruction("show $t1,0",
                "SHOW: display a value on a scoreboard port",
                BasicInstructionFormat.I_FORMAT,
                "111000 00000 fffff ssssssssssssssss",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int[] o = statement.getOperands();
                        validatePort(o[1], statement);
                        SystemIO.printString(Integer.toString(player(o[0])) + "\n");
                    }
                }));

        instructionList.add(new BasicInstruction("idle",
                "IDLE: wait for one play cycle",
                BasicInstructionFormat.R_FORMAT,
                "110011 00000 00000 00000 00000 000000",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException { }
                }));

        instructionList.add(new BasicInstruction("whistle",
                "WHISTLE: end the match",
                BasicInstructionFormat.R_FORMAT,
                "110010 00000 00000 00000 00000 000000",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        throw new ProcessingException();
                    }
                }));

        instructionList.add(new BasicInstruction("return",
                "RETURN: return to the address in R7 ($a3)",
                BasicInstructionFormat.R_FORMAT,
                "110001 00000 00000 00000 00000 000000",
                new SimulationCode() {
                    public void simulate(ProgramStatement statement)
                            throws ProcessingException {
                        int target = player(7) & 0xFFF;
                        Globals.instructionSet.processJump(
                                (RegisterFile.getProgramCounter() & 0xF0000000)
                                | (target << 2));
                    }
                }));
    }
}

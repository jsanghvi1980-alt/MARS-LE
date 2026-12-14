# GoalLine-16 Demo Video Script, under 5 minutes

## 0:00-0:30, introduction

“Hi, my project is GoalLine-16, a soccer-themed 16-bit assembly language implemented in MARS LE. I chose Route 1, so I will run two programs written in my language. The first demonstrates control flow, and the second demonstrates memory and logic.”

## 0:30-1:15, show the language

Open the MARS language menu and select GoalLine-16. Briefly show the register mapping in `GOALLINE16_BUILD.md`: `$zero` is R0, `$at` is R1, `$v0` is R2, and so on. Point out that soccer names are readable aliases for precise operations: `PASS`, `CHECK`, `RUN`, `SHOW`, and `WHISTLE`.

## 1:15-2:35, demo 1

Open `GoalLine16_demo.asm`. Say: “This program starts with a counter of 5 and a total of 0. PASS adds the counter to the total. SCOREI decreases the counter. CHECK tests for zero, and RUN repeats the loop.” Assemble and run the program.

Input: none. Expected output: 15. Show the MARS output and say: “The actual output is 15, so the first program matches its expected result.”

## 2:35-3:50, demo 2

Open `GoalLine16_memory_demo.asm`. Say: “This program stores 21 in field memory, fetches it, loads 7, and uses SWITCH, which is XOR.” Assemble and run the program.

Input: none. Expected output: 18 because 21 XOR 7 equals 18. Show the MARS output and say: “The actual output is 18, so the second program also matches its expected result.”

## 3:50-4:30, testing and conclusion

Show the repository README or test results. Say: “The standalone implementation passed 20 unit tests and 10 fixture tests. The tests include normal cases, edge cases, invalid source, invalid encodings, memory, branches, and I/O. The main limitation is that MARS uses 32-bit carrier instructions and MIPS register names, so the adapter documents that mapping while preserving GoalLine-16 semantics. The next improvement would be a GoalLine-specific editor syntax and automated MARS regression tests. Thank you.”

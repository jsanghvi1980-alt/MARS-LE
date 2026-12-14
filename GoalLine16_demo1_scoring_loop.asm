# GoalLine-16 MARS LE demonstration.
# MARS uses MIPS register spellings for GoalLine player registers:
# R0=$zero, R1=$at, R2=$v0, R3=$v1, R4=$a0, R5=$a1, R6=$a2, R7=$a3.
# GoalLine metadata is written as comments in MARS; the core instructions run below.

        scorei $at,$zero,5
        scorei $v0,$zero,0
goal:   pass   $v0,$v0,$at
        scorei $at,$at,-1
        check  $at,$zero,done
        run    goal
done:   show   $v0,0
        whistle

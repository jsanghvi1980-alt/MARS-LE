# Demo 2: memory and bitwise play.
# Expected output: 18
        scorei $at,$zero,21
        save   $at,10($zero)
        fetch  $v0,10($zero)
        scorei $v1,$zero,7
        switch $a0,$v0,$v1
        show   $a0,0
        whistle

@ Gravure shoot hints, assembled by build_code_ips.apply_gravure_yaw_arrows (keystone, ARM mode).
@ Runs once per frame in place of the call to 0x154A0C at the end of the shoot state machine.
@ r4 = shoot object, r5 = wanted arrows as a mask (bit 0 left, 1 right, 2 up, 3 down), r6 = distance to the
@ nearest good yaw sector.
@ Yaw: word 0x5EC4 holds the current yaw sector in bits 20-22 and the two good sectors in bits 23-26 and 27-30
@ (a good sector above 7 never matches). Yaw grows when the Circle Pad is pushed right and the sector
@ number falls as yaw grows, so (sector - good) mod 8 counts the steps to push right.
@ Tilt: word 0x5EC8 holds the current tilt state in nibble 0 and the required one in nibble 1. State 0 needs the
@ console tipped (pitch below -0.2), state 1 level; a mismatch shows the down or up arrow.
    push {r0, r4-r9, lr}
    ldr r4, [r0, #0x3c]
    mov r5, #0
    mov r6, #9
    add r7, r4, #0x5c00
    ldr r0, [r7, #0x200]            @ shoot state
    cmp r0, #0x78
    bne decided
    ldr r0, [r7, #0x2b8]            @ same "shot in progress" test as the UI updater at 0x1550E4
    tst r0, #0x1f80000
    beq decided
    ldr r1, [r7, #0x2c4]
    lsr r0, r1, #20
    and r0, r0, #7                  @ current sector
    lsr r2, r1, #23
    and r2, r2, #0xf                @ good sector A
    lsr r3, r1, #27
    and r3, r3, #0xf                @ good sector B
    cmp r2, #7
    bhi skip_a
    sub r1, r0, r2
    and r1, r1, #7
    cmp r1, #0
    beq inside
    cmp r1, #4
    movls r2, r1
    movls ip, #2
    rsbhi r2, r1, #8
    movhi ip, #1
    cmp r2, r6
    movlo r6, r2
    movlo r5, ip
skip_a:
    cmp r3, #7
    bhi tilt
    sub r1, r0, r3
    and r1, r1, #7
    cmp r1, #0
    beq inside
    cmp r1, #4
    movls r2, r1
    movls ip, #2
    rsbhi r2, r1, #8
    movhi ip, #1
    cmp r2, r6
    movlo r6, r2
    movlo r5, ip
    b tilt
inside:
    mov r5, #0
tilt:
    ldr r0, [r7, #0x2c8]
    and r1, r0, #0xf               @ current tilt state
    lsr r2, r0, #4
    and r2, r2, #0xf               @ required tilt state
    cmp r1, r2
    beq decided
    cmp r2, #0
    orreq r5, r5, #8               @ needs tipping: down arrow
    orrne r5, r5, #4               @ tipped too far: up arrow
decided:
    mov r6, #0
    adr r8, names
loop:
    add r0, r4, #0x1000
    add r0, r0, #0x750              @ layout manager
    mov r1, #1                      @ upper screen layout
    mov r2, r8
    bl 0x2296fc                     @ find pane record by name
    mov r9, r0
    add r0, r4, #0x1000
    add r0, r0, #0x750
    mov r1, #1
    mov r2, r9
    mov r3, #1
    tst r5, r3, lsl r6
    beq hide
    mvn r3, #0
    bl 0x2286dc                     @ show
    b next
hide:
    bl 0x228c34                     @ hide
next:
    add r8, r8, #16
    add r6, r6, #1
    cmp r6, #4
    blo loop
    pop {r0, r4-r9, lr}
    b 0x154a0c
names:
    .ascii "yaw_arrow_l\0\0\0\0\0"
    .ascii "yaw_arrow_r\0\0\0\0\0"
    .ascii "tilt_arrow_u\0\0\0\0"
    .ascii "tilt_arrow_d\0\0\0\0"

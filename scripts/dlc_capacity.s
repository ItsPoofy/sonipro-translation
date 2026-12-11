.arm
ensure_storage:
    push {r4, lr}
    ldr r4, =0x37bea0
    ldr r0, [r4]
    cmp r0, #0
    bne storage_ready
    ldr r0, =0x12a00
    bl 0x1fb888
    str r0, [r4]
    add r1, r0, #0x2c00
    str r1, [r4, #4]
    add r1, r0, #0xf800
    str r1, [r4, #8]
storage_ready:
    mov r0, r4
    pop {r4, pc}

reset_records:
    push {r4, lr}
    bl ensure_storage
    mov r4, r0
    ldr r0, [r4]
    ldr r1, =0x12a00
    bl 0x231288
    mov r0, #0
    str r0, [r4, #0xb00]
    mov r0, r4
    pop {r4, pc}

write_record:
    cmp r1, #64
    bxhs lr
    mov ip, r2
    add r3, r1, r1, lsl #1
    add r1, r3, r1, lsl #3
    ldr r0, [r0]
    add r0, r0, r1, lsl #4
    mov r1, ip
    mov r2, #0xb0
    ldr ip, =0x231624
    bx ip

get_record:
    cmp r1, #64
    movhs r0, #0
    bxhs lr
    add r2, r1, r1, lsl #1
    add r1, r2, r1, lsl #3
    ldr r0, [r0]
    add r0, r0, r1, lsl #4
    bx lr

store_staging_record:
    ldr ip, =0x37bea0
    ldr ip, [ip, #4]
    add r0, ip, r0, lsl #4
    b 0x156498

store_content_index:
    ldr ip, =0x37bea0
    ldr ip, [ip, #4]
    add r1, ip, r1, lsl #4
    strh r0, [r1, #0xe]
    b 0x1564c0

read_staging_record:
    ldr r5, =0x37bea0
    ldr r5, [r5, #4]
    add r5, r5, r0, lsl #4
    b 0x156568

equipped_item_metadata:
    ldr r2, =0x37bea0
    ldr r2, [r2, #4]
    add r2, r2, r0, lsl #4
    b 0x14e26c

outfit_list_metadata:
    ldr r3, =0x37bea0
    ldr r3, [r3, #4]
    add r0, r3, r0, lsl #4
    b 0x14f820

catalogue_output:
    push {r0, r1, r3, lr}
    bl ensure_storage
    ldr r2, [r0, #8]
    pop {r0, r1, r3, lr}
    b 0x221b1c

catalogue_record:
    sub r1, r1, r8
    ldr ip, =0x37bea0
    ldr ip, [ip, #8]
    add sb, ip, r1
    bx lr

.ltorg

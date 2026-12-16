"""Western player names, preserving the retail 12-byte save field."""
from dlc_capacity import assemble


def apply_name_keyboard(code, report):
    # build_code_ips checks the complete retail SHA-1 before patching.
    def patch(address, instructions):
        offset = address - 0x100000
        data = assemble(instructions, address)
        code[offset:offset + len(data)] = data
        return address + len(data)

    # The keyboard copies its result AFTER the applet returns. Use the end of
    # its 0x400-byte work area, before the allocation pointers at +0x400.
    # The old name object only has room for eight UTF-16 code units.
    buffer = 0x44AAC8 + 0x3E0
    literal = 0x2AF668

    def load_buffer(address, register):
        patch(address, f"ldr {register}, [pc, #{literal - address - 8}]")

    patch(literal, f".word {buffer}")
    load_buffer(0x2AF4C0, "r1")
    load_buffer(0x2AF700, "r2")
    load_buffer(0x2AF784, "r2")
    load_buffer(0x2AF7E0, "r6")
    for address in (0x2AF4C8, 0x2AF7E8):
        patch(address, "mov r0, #12")

    # The initializer already disables prediction. Override keyboard type instead.
    patch(0x2AFE80, "mov r0, #3")
    patch(0x2AFE88, "str r0, [r8]")

    # The applet copies exactly the reported length without a terminator.
    # Reject unsupported input before confirmation so conversion cannot truncate.
    load_buffer(0x2AF5A0, "r0")
    end = patch(0x2AF5A4, """
        ldr r1, [r4, #0x30]
        mov r2, #0
        cmp r1, #12
        bhi invalid
        add r3, r0, r1, lsl #1
        strh r2, [r3]
    scan:
        cmp r0, r3
        beq done
        ldrh ip, [r0], #2
        cmp ip, #32
        blo invalid
        cmp ip, #126
        bhi invalid
        cmp ip, #32
        movne r2, r1
        b scan
    invalid:
        mov r2, #0
    done:
        str r2, [r4, #0x30]
        b 0x2af66c
    """)
    assert end <= 0x2AF600

    # Reset clears the keyboard work area. Preserve the previous input across
    # that call so rejecting the confirmation still lets the player edit it.
    patch(0x2AF7B4, "bl 0x2af600")
    load_buffer(0x2AF600, "r0")
    end = patch(0x2AF604, """
        push {r4-r10, lr}
        ldm r0, {r4-r10}
        bl 0x2afcc4
        ldr r0, [pc, #0x50]
        stm r0, {r4-r10}
        pop {r4-r10, pc}
    """)
    assert end <= literal
    report.append("Western keyboard and 12-character ASCII player names")

/* Offline hypothesis, not safe for deployment. 
 * entry 0x0201C170 and cave 0x0209C31A are UNVERIFIED virtual mappings.
 * Delegate to the original getter for all IDs, then change only the first
 * returned word for CBK-RGB01 status (ID 0x121), keeping the other 60 bytes
 * and preserving the original getter's r0 return value and callee-saved regs.
 */
.syntax unified
.thumb
.section .text.entry,"ax",%progbits
.global entry_hook
.thumb_func
entry_hook:
    b.w rgb01_wrapper

.section .text.hook,"ax",%progbits
.global rgb01_wrapper
.thumb_func
rgb01_wrapper:
    push {r4,r5,r6,lr}
    mov r4, r0               /* original output buffer */
    mov r5, r1               /* original setting ID */
    bl original_thunk        /* original getter with saved prologue */
    mov r6, r0               /* preserve original return value */
    movs r2, #255
    adds r2, #34             /* 0x121 */
    cmp r5, r2
    bne finish
    cmp r4, #0
    beq finish
    movs r2, #1
    str r2, [r4]             /* preserve remaining 60 bytes */
finish:
    mov r0, r6
    pop {r4,r5,r6,pc}

.thumb_func
original_thunk:
    /* Original 4 bytes overwritten at function entry */
    push {r0-r7,lr}
    movs r6,r3
    b.w original_resume

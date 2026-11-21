/* Static experiment only. NOT validated as safe to execute, boot or flash.
 * Thumbnail-2 big-endian, prototype of a generic-getter interception.
 */
.syntax unified
.thumb
.section .text.entry,"ax",%progbits
.global entry_hook
.thumb_func
entry_hook:
    b.w rgb01_hook

.section .text.hook,"ax",%progbits
.global rgb01_hook
.thumb_func
rgb01_hook:
    push {r2}
    movs r2, #255
    adds r2, #34
    cmp r1, r2
    pop {r2}
    bne original
    cmp r0, #0
    beq original
    movs r1, #1
    str r1, [r0]
    movs r0, #0
    bx lr
original:
    push {r0-r7,lr}
    movs r6, r3
    b.w resume_original

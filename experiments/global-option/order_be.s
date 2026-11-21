.syntax unified
.thumb
.section .text,"ax"
.global _start
.thumb_func
_start:
.incbin "order_be.bin"

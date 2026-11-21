SECTIONS {
  . = 0x0201C170;
  .text.entry : { *(.text.entry) }
  . = 0x0209C31A;
  .text.hook : { *(.text.hook) }
  resume_original = 0x0201C175;
}

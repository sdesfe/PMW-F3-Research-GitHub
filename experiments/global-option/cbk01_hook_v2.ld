SECTIONS {
  . = 0x0201C170;
  .text.entry : { *(.text.entry) }
  . = 0x0209C31A;
  .text.hook : { *(.text.hook) }
  original_resume = 0x0201C174;
}

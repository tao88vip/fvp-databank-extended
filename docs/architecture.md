# Architecture

The patch has three independent layers:

1. HCB code registration
2. NVSG atlas generation
3. graph archive replacement

## HCB

The original Data Bank registration block is bypassed. All supported normal
buttons are registered in appended bytecode using a column-major layout.

AUTO SAVE uses internal command `99`; the page hook maps it back to page `46`.

## Atlas

The original `slf_prt_sheet` remains unchanged for banks `1..45`. New rows are
appended for banks `46..74,84..108`:

```text
y=712 normal
y=762 hover
y=812 selected
```

Glyphs are extracted from the user's original atlas. No external font is used.

## graph.bin

Only the `slf_prt_sheet` entry is replaced. Entry count, filename table and entry
order remain unchanged.

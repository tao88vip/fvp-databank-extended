# Compatibility

## Supported

- Sakura, Moyu. Moeli localization, HCB `946877DD...C789B`
- Sakura, Moyu. Steam v1.18.2, HCB `920B3EE1...31257D`
- graph `555824B2...47C129AE`

## Not supported

- Other FVP games
- Other Sakura HCB versions
- Combining both profile HCBs
- Publishing or distributing commercial game resources

## Reserved slots

```text
AUTO SAVE: 361..368
Text jump: 600..663
```

Bank `46` is AUTO SAVE. Banks `75..83` are omitted to avoid the text-jump range.

## fvp-text-jump

The main Moeli Data Bank release is independent of `fvp-text-jump`.

- Both patches can be installed together.
- `fvp-text-jump` remains a separate project and is not bundled in the main release.
- The optional combined build is available for compatibility verification.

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

- Both patches can be installed together when using the Sakura HCB implementation
  (`hcb` branch / 1.06 stable).
- `fvp-text-jump` remains a separate project and is not bundled in the main release.
- The optional combined build is available for compatibility verification.

As of 2026-12-13, the `hcb` branch still uses a fixed 64-entry ring beginning at
`s600`, so its compatibility range is unchanged. The engine-layer implementation on
the `main` branch since 1.10 uses snapshot storage with memory and disk budgets instead
of those fixed HCB slots, but it does not provide a Sakura engine-layer adapter.
Version 1.11 adds FHD support for two other titles and does not affect the Sakura range.

`Sakura-1440p-patch` since 1.23 captures in-memory snapshots and persists manual-save
history under `rewind-history/`; it no longer writes these slots for every dialogue.
Its RFVP save manager still recognizes `s600..s663` as legacy rewind slots and can read
the older `RWH1` and `RWH2` history chunks. The range remains reserved here to keep old
saves, older patch versions, and future implementation changes from colliding without
visible feedback.

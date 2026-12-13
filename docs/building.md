# Building

## Requirements

- Python 3.9+
- Rust stable
- User-owned copies of the corresponding game files

## 1. Verify base files

Compare `Sakura.hcb` and `graph.bin` with the hashes in:

```text
profiles/sakura-moyu/moeli.json
profiles/sakura-moyu/steam.json
```

## 2. Build nvsg tools

```powershell
cargo build --release --manifest-path tools/nvsg_pack/Cargo.toml
```

## 3. Extract the original atlas

```powershell
python tools/python/extract_named_entry.py <graph.bin> slf_prt_sheet slf_prt_sheet.nvsg
tools/nvsg_pack/target/release/nvsg_pack.exe unpack slf_prt_sheet.nvsg --output slf_prt_sheet.png
```

## 4. Build the Bank 108 atlas

```powershell
tools/nvsg_pack/target/release/atlas_builder.exe slf_prt_sheet.png slf_prt_sheet.banks108.png
tools/nvsg_pack/target/release/nvsg_pack.exe pack --type single32 --output slf_prt_sheet.banks108.nvsg slf_prt_sheet.banks108.png
```

## 5. Build HCB

Moeli:

```powershell
python tools/python/build_moeli.py <original-Sakura.hcb> databank.pre-jump.hcb
python tools/python/verify_moeli.py databank.pre-jump.hcb
```

主发布产物到此完成。若需要与 `fvp-text-jump` 同时使用：

```powershell
python tools/python/combine_textjump.py databank.pre-jump.hcb Sakura.with-text-jump.hcb
python tools/python/verify_moeli.py Sakura.with-text-jump.hcb --with-text-jump
```

Steam:

```powershell
python tools/python/build_steam.py <Steam-Sakura.hcb> Sakura.patched.hcb
python tools/python/verify_steam.py Sakura.patched.hcb
```

## 6. Build graph

```powershell
python tools/python/replace_archive_entry.py <original-graph.bin> slf_prt_sheet slf_prt_sheet.banks108.nvsg graph.patched.bin
python tools/python/verify_archive_replacement.py <original-graph.bin> graph.patched.bin --replacement-name slf_prt_sheet --replacement-file slf_prt_sheet.banks108.nvsg
```

Generated `.hcb`, `.bin`, `.nvsg` and `.png` files are intentionally ignored by Git.

# Install and uninstall

Prebuilt v23 packages are available from
<https://github.com/tao88vip/fvp-databank-extended/releases/tag/v23>.
Each package includes a profile, installer, uninstaller, payload files, and
`SHA256SUMS.txt`.

The installer expects already-built HCB and graph files. It does not build them
and it does not download game resources.

## Install

```powershell
pwsh ./tools/install/Install-DataBankExtended.ps1 `
  -Profile moeli `
  -GameDir "<game>" `
  -PatchedHcb "<Sakura.hcb>" `
  -PatchedGraph "<graph.bin>"
```

For the optional text-jump composition:

```powershell
pwsh ./tools/install/Install-DataBankExtended.ps1 `
  -Profile moeli -WithTextJump `
  -GameDir "<game>" `
  -PatchedHcb "<combined Sakura.hcb>" `
  -PatchedGraph "<graph.bin>"
```

Steam:

```powershell
pwsh ./tools/install/Install-DataBankExtended.ps1 `
  -Profile steam `
  -GameDir "<game>" `
  -PatchedHcb "<Sakura.hcb>" `
  -PatchedGraph "<graph.bin>"
```

## Safety model

The installer:

1. Verifies both base file hashes.
2. Verifies both replacement hashes.
3. Copies byte-for-byte backups into `.fvp-databank-extended/backup-v23`.
4. Moves the current hardlink or file out of the active path.
5. Installs the replacement and verifies the result.
6. Writes `.fvp-databank-extended/install.json`.

Moving a hardlink only removes that directory entry. The file in the other
hardlinked location is not modified.

## Uninstall

```powershell
pwsh ./tools/install/Uninstall-DataBankExtended.ps1 -GameDir "<game>"
```

The uninstaller verifies the currently installed hashes before restoring the
saved originals. If a file was changed after installation, it refuses to
overwrite it.

import argparse
import hashlib
import struct
from pathlib import Path


class Archive:
    def __init__(self, path: Path):
        self.path = path
        self.file = path.open("rb")
        self.count, self.names_size = struct.unpack("<II", self.file.read(8))
        self.records = list(
            struct.iter_unpack("<III", self.file.read(self.count * 12))
        )
        self.names = self.file.read(self.names_size)
        self.entries = []
        for name_start, offset, size in self.records:
            name_end = self.names.index(0, name_start)
            name = self.names[name_start:name_end].decode("cp932", "replace")
            self.entries.append((name, offset, size))

    def digest(self, index: int) -> str:
        _, offset, size = self.entries[index]
        self.file.seek(offset)
        digest = hashlib.sha256()
        remaining = size
        while remaining:
            chunk = self.file.read(min(remaining, 8 * 1024 * 1024))
            if not chunk:
                raise RuntimeError(f"Truncated entry {self.entries[index][0]}")
            digest.update(chunk)
            remaining -= len(chunk)
        return digest.hexdigest()

    def close(self) -> None:
        self.file.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("original", type=Path)
    parser.add_argument("patched", type=Path)
    parser.add_argument("--replacement-name", required=True)
    parser.add_argument("--replacement-file", type=Path, required=True)
    args = parser.parse_args()

    original = Archive(args.original)
    patched = Archive(args.patched)
    try:
        if original.count != patched.count:
            raise RuntimeError(
                f"entry count changed: {original.count} -> {patched.count}"
            )
        if original.names != patched.names:
            raise RuntimeError("archive filename table changed")
        if [e[0] for e in original.entries] != [e[0] for e in patched.entries]:
            raise RuntimeError("archive entry order changed")

        changed = []
        for index, (name, _, old_size) in enumerate(original.entries):
            new_size = patched.entries[index][2]
            if old_size != new_size or original.digest(index) != patched.digest(index):
                changed.append((name, old_size, new_size))

        if len(changed) != 1 or changed[0][0] != args.replacement_name:
            raise RuntimeError(f"unexpected changed entries: {changed}")

        matched = [
            index
            for index, (name, _, _) in enumerate(patched.entries)
            if name == args.replacement_name
        ]
        if len(matched) != 1:
            raise RuntimeError(f"expected one replacement entry, found {len(matched)}")
        replacement_digest = hashlib.sha256(args.replacement_file.read_bytes()).hexdigest()
        if patched.digest(matched[0]) != replacement_digest:
            raise RuntimeError("packed replacement does not match source asset")

        name, old_size, new_size = changed[0]
        print(f"entries={patched.count}")
        print(f"changed={name}")
        print(f"old_size={old_size}")
        print(f"new_size={new_size}")
        print(f"replacement_sha256={replacement_digest}")
        print("verification=PASS")
    finally:
        original.close()
        patched.close()


if __name__ == "__main__":
    main()

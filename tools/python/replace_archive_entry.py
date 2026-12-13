import argparse
import os
import shutil
import struct
from pathlib import Path


def copy_exact(source, target, length, chunk_size=8 * 1024 * 1024):
    remaining = length
    while remaining:
        chunk = source.read(min(remaining, chunk_size))
        if not chunk:
            raise RuntimeError("Unexpected end of input archive")
        target.write(chunk)
        remaining -= len(chunk)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("name")
    parser.add_argument("replacement", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    replacement = args.replacement.read_bytes()
    temp_output = args.output.with_name(args.output.name + ".tmp")
    matches = []

    with args.archive.open("rb") as source, temp_output.open("wb") as target:
        count, names_size = struct.unpack("<II", source.read(8))
        table = list(struct.iter_unpack("<III", source.read(count * 12)))
        names = source.read(names_size)

        for index, (name_start, _offset, _size) in enumerate(table):
            name_end = names.index(0, name_start)
            name = names[name_start:name_end].decode("cp932", "replace")
            if name == args.name:
                matches.append(index)
        if len(matches) != 1:
            raise RuntimeError(f"Expected one {args.name!r}, found {len(matches)}")
        replace_index = matches[0]

        target.write(struct.pack("<II", count, names_size))
        target.write(b"\0" * (count * 12))
        target.write(names)

        new_table = []
        for index, (_name_start, old_offset, old_size) in enumerate(table):
            source.seek(old_offset)
            offset = target.tell()
            size = len(replacement) if index == replace_index else old_size
            if index == replace_index:
                target.write(replacement)
            else:
                copy_exact(source, target, old_size)
            new_table.append((table[index][0], offset, size))

        target.seek(8)
        for record in new_table:
            target.write(struct.pack("<III", *record))

    os.replace(temp_output, args.output)
    print(f"archive={args.archive}")
    print(f"name={args.name}")
    print(f"old_size={table[replace_index][2]}")
    print(f"new_size={len(replacement)}")
    print(f"output={args.output}")
    print(f"output_size={args.output.stat().st_size}")


if __name__ == "__main__":
    main()

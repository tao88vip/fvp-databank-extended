import argparse
import struct
from pathlib import Path


def read_entry(archive_path: Path, wanted_name: str) -> tuple[int, bytes, int]:
    with archive_path.open("rb") as archive:
        count, names_size = struct.unpack("<II", archive.read(8))
        records = list(struct.iter_unpack("<III", archive.read(count * 12)))
        names = archive.read(names_size)

        found = []
        for index, (name_start, offset, size) in enumerate(records):
            name_end = names.index(0, name_start)
            name = names[name_start:name_end].decode("cp932", "replace")
            if name == wanted_name:
                found.append((index, offset, size))

        if len(found) != 1:
            raise RuntimeError(f"Expected one {wanted_name!r}, found {len(found)}")

        index, offset, size = found[0]
        archive.seek(offset)
        return index, archive.read(size), size


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("name")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    index, payload, size = read_entry(args.archive, args.name)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(payload)
    print(f"entry={index} name={args.name} size={size}")
    print(f"output={args.output}")


if __name__ == "__main__":
    main()

import argparse
import hashlib
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("databank_hcb", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--text-jump-dir",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "third_party" / "fvp-text-jump",
    )
    args = parser.parse_args()

    sys.path.insert(0, str(args.text_jump_dir.resolve()))
    import build_sakura

    source = args.databank_hcb.read_bytes()
    source_hash = hashlib.sha256(source).hexdigest()
    build_sakura.ORIGINAL = source_hash
    delta, result = build_sakura.build(source)
    args.output.write_bytes(result)

    print(f"databank_sha256={source_hash}")
    print(f"output_size={len(result)}")
    print(f"output_sha256={delta['patched']}")


if __name__ == "__main__":
    main()

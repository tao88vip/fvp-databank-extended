import argparse
import hashlib
import struct
from pathlib import Path


ORIGINAL_SHA256 = "946877dd0ed8fbf318ba5c73d20afd46b9dcdc200aa7e8edc610c437cc1c789b"
AUTO_SAVE_COMMAND = 99
BANK_COUNT = 108
SLOT_LIMIT = 864
NEW_BANK_START = 47
NEW_BANK_COUNT = 37
BANK_COLUMN_X = (30, 62, 94, 126, 158)
BANK_BUTTON_WIDTH = 30
BANK_ROW_PITCH = 30
ORIGINAL_BANK_COLUMN_X = (70, 105, 140)
NEW_BANK_UV_Y = 712
BUTTON_ORDER = (
    tuple(range(1, 46))
    + tuple(range(47, 75))
    + tuple(range(84, 109))
)
COLUMN_HEIGHTS = (20, 20, 20, 21, 17)


def build_button_layout():
    layout = {}
    index = 0
    for column, height in enumerate(COLUMN_HEIGHTS):
        for row in range(height):
            layout[BUTTON_ORDER[index]] = (
                BANK_COLUMN_X[column],
                80 + row * BANK_ROW_PITCH,
                column,
                row,
            )
            index += 1
    if index != len(BUTTON_ORDER):
        raise ValueError("button layout does not cover every bank")
    return layout


BUTTON_LAYOUT = build_button_layout()
DISPLAY_NUMBER = {
    bank: display
    for display, bank in enumerate(BUTTON_ORDER, start=1)
}
POSITION_TO_BANK = {
    (column, row): bank
    for bank, (_, _, column, row) in BUTTON_LAYOUT.items()
}


def bank_uv(bank):
    if bank <= 24:
        return (bank - 1) * 30, 432
    if bank <= 45:
        return (bank - 25) * 30, 457
    return (bank - 46) * 30, NEW_BANK_UV_Y


def nearby_bank(column, row, direction):
    if direction < 0:
        columns = range(column - 1, -1, -1)
    else:
        columns = range(column + 1, len(BANK_COLUMN_X))
    for candidate_column in columns:
        for candidate_row in range(row, -1, -1):
            bank = POSITION_TO_BANK.get((candidate_column, candidate_row))
            if bank is not None:
                return bank
    return None


def button_navigation(bank):
    _, _, column, row = BUTTON_LAYOUT[bank]
    up = POSITION_TO_BANK.get((column, row - 1), 100)
    down = POSITION_TO_BANK.get((column, row + 1), AUTO_SAVE_COMMAND)
    if column == 0:
        left = 114 if row < 4 else 115 if row < 8 else 116 if row < 12 else 117
    else:
        left = nearby_bank(column, row, -1)
    if column == len(BANK_COLUMN_X) - 1:
        right = 110 if row < 4 else 111 if row < 8 else 112 if row < 12 else 113
    else:
        right = nearby_bank(column, row, 1)
    return up, down, left, right

BANK_X_OPERAND_ADDRESSES = (
    0x3C0CB, 0x3C0FB, 0x3C12B, 0x3C15C, 0x3C18D,
    0x3C1BE, 0x3C1F0, 0x3C222, 0x3C254, 0x3C286,
    0x3C2B8, 0x3C2EA, 0x3C31C, 0x3C34E, 0x3C380,
    0x3C3B2, 0x3C3E3, 0x3C414, 0x3C446, 0x3C478,
    0x3C4AA, 0x3C4DC, 0x3C50E, 0x3C540, 0x3C572,
    0x3C5A3, 0x3C5D4, 0x3C605, 0x3C636, 0x3C667,
    0x3C699, 0x3C6CB, 0x3C6FD, 0x3C730, 0x3C763,
    0x3C796, 0x3C7C9, 0x3C7FC, 0x3C82F, 0x3C862,
    0x3C895, 0x3C8C8, 0x3C8FB, 0x3C92E, 0x3C961,
)

BANK_WIDTH_OPERAND_ADDRESSES = (
    0x3C0D4, 0x3C104, 0x3C135, 0x3C166, 0x3C197,
    0x3C1C9, 0x3C1FB, 0x3C22D, 0x3C25F, 0x3C291,
    0x3C2C3, 0x3C2F5, 0x3C327, 0x3C359, 0x3C38B,
    0x3C3BC, 0x3C3ED, 0x3C41F, 0x3C451, 0x3C483,
    0x3C4B5, 0x3C4E7, 0x3C519, 0x3C54B, 0x3C57C,
    0x3C5AD, 0x3C5DE, 0x3C60F, 0x3C640, 0x3C672,
    0x3C6A4, 0x3C6D6, 0x3C709, 0x3C73C, 0x3C76F,
    0x3C7A2, 0x3C7D5, 0x3C808, 0x3C83B, 0x3C86E,
    0x3C8A1, 0x3C8D4, 0x3C907, 0x3C93A, 0x3C96D,
)


def push_i8(code, value):
    if not 0 <= value <= 0xFF:
        raise ValueError(value)
    code.extend((0x0C, value))


def push_i16(code, value):
    if not 0 <= value <= 0xFFFF:
        raise ValueError(value)
    code.append(0x0B)
    code.extend(struct.pack("<H", value))


def push_nil(code):
    code.append(0x08)


def push_global(code, value):
    code.append(0x0F)
    code.extend(struct.pack("<H", value))


def push_stack(code, value):
    if not -128 <= value <= 127:
        raise ValueError(value)
    code.extend((0x10, value & 0xFF))


def pop_stack(code, value):
    if not -128 <= value <= 127:
        raise ValueError(value)
    code.extend((0x16, value & 0xFF))


def put_global(code, value):
    code.append(0x15)
    code.extend(struct.pack("<H", value))


def branch(code, opcode, target, fixups):
    code.append(opcode)
    if isinstance(target, str):
        fixups.append((len(code), target))
        code.extend(b"\0\0\0\0")
    else:
        code.extend(struct.pack("<I", target))


def small_op(code, value):
    if not 0 <= value <= 0xFF:
        raise ValueError(value)
    code.extend((0x0C, value))


def emit_bank_button(code, bank, x, y, uv_x, uv_y, up, down, left, right):
    # Mirrors the argument layout used by f_0003C0A6 for DATA BANK 1-45.
    push_i8(code, 3)
    push_i8(code, 0)
    push_i16(code, 2501)
    push_i16(code, x)
    push_i16(code, y)
    push_i16(code, uv_x)
    push_i16(code, uv_y)
    push_i8(code, BANK_BUTTON_WIDTH)
    push_i8(code, 25)
    push_i8(code, up)
    push_i8(code, down)
    push_i8(code, left)
    push_i8(code, right)
    push_i16(code, 500)
    push_i8(code, bank)
    push_global(code, 3533)
    push_i8(code, bank)
    for _ in range(5):
        push_nil(code)
    branch(code, 0x02, 245725, [])


def build(source):
    source_hash = hashlib.sha256(source).hexdigest()
    if source_hash != ORIGINAL_SHA256:
        raise ValueError(f"Unsupported base HCB: {source_hash}")

    end = struct.unpack_from("<I", source, 0)[0]
    code = bytearray()
    labels = {}
    fixups = []
    edits = []

    def label(name):
        labels[name] = end + len(code)

    def rel_jump(opcode, target):
        branch(code, opcode, target, fixups)

    def patch_u8(address, expected, replacement):
        if source[address] != expected:
            raise ValueError(
                f"Unexpected byte at 0x{address:X}: "
                f"expected {expected:02X}, got {source[address]:02X}"
            )
        edits.append((address, bytes((replacement,))))

    def patch_u16(address, expected, replacement):
        actual = struct.unpack_from("<H", source, address)[0]
        if actual != expected:
            raise ValueError(
                f"Unexpected word at 0x{address:X}: "
                f"expected {expected}, got {actual}"
            )
        edits.append((address, struct.pack("<H", replacement)))

    # Register every normal button in the requested column-major order, then
    # replay the first two instructions of the original AUTO SAVE registration.
    # Banks 75-83 are intentionally absent because they overlap the text-jump
    # temporary slots s600..s663.
    label("new_banks")
    for bank in BUTTON_ORDER:
        x, y, _, _ = BUTTON_LAYOUT[bank]
        uv_x, uv_y = bank_uv(bank)
        up, down, left, right = button_navigation(bank)
        emit_bank_button(
            code,
            bank,
            x,
            y,
            uv_x,
            uv_y,
            up,
            down,
            left,
            right,
        )

    push_i8(code, 3)
    push_i8(code, 0)
    push_i16(code, 2501)
    rel_jump(0x06, 0x3C993)

    # DATA BANK buttons use GT[1747] as the page selector. Keep 1-60 unchanged
    # and translate the relocated AUTO SAVE command back to page 46.
    label("map_auto_save")
    # f_00090E1B allocates local slot 0 at function entry. Preserve the page
    # value there while comparing it; push_stack reads locals, not the value
    # stack, so using push_stack(-1) here would store Nil for every Bank.
    pop_stack(code, 0)
    push_stack(code, 0)
    push_i8(code, AUTO_SAVE_COMMAND)
    code.append(0x22)  # set_e
    rel_jump(0x07, "normal_page")
    push_i8(code, 46)
    put_global(code, 3533)
    rel_jump(0x06, "store_page")
    label("normal_page")
    push_stack(code, 0)
    put_global(code, 3533)
    label("store_page")
    push_nil(code)
    branch(code, 0x02, 245926, fixups)
    rel_jump(0x06, 0x90E48)

    # Resolve appended-code labels.
    for offset, target in fixups:
        struct.pack_into("<I", code, offset, labels[target] if isinstance(target, str) else target)

    # Bypass the original fixed 45-button registration block and use the
    # appended column-major registrations for all normal buttons.
    if source[0x3C0C3:0x3C0C5] != bytes.fromhex("0c 03"):
        raise ValueError("Unexpected first DATA BANK registration")
    edits.append(
        (
            0x3C0C3,
            bytes((0x06,))
            + struct.pack("<I", labels["new_banks"])
            + bytes((0x04,)),
        )
    )

    # Retain the original AUTO SAVE hook for callers that enter the block
    # directly; the normal in-function path reaches the appended code above.
    if source[0x3C98C:0x3C991] != bytes.fromhex("0c 03 0c 00 0b"):
        raise ValueError("Unexpected DATA BANK AUTO SAVE prologue")
    edits.append(
        (
            0x3C98C,
            bytes((0x06,))
            + struct.pack("<I", labels["new_banks"])
            + bytes((0x04, 0x04)),
        )
    )

    # Intercept the type-3 page selector just before it is stored in g3533.
    if source[0x90E3F:0x90E48] != bytes.fromhex("15 cd 0d 08 02 a6 c0 03 00"):
        raise ValueError("Unexpected type-3 DATA BANK selector")
    edits.append(
        (
            0x90E3F,
            bytes((0x06,))
            + struct.pack("<I", labels["map_auto_save"])
            + bytes((0x04, 0x04, 0x04, 0x04)),
        )
    )

    # The fourth column is reachable from the third column. Bank 45 points to
    # Bank 61, the same row in the extended fourth column.
    right_addresses = {
        31: 0x3C6AD,
        32: 0x3C6DF,
        33: 0x3C712,
        34: 0x3C745,
        35: 0x3C778,
        36: 0x3C7AB,
        37: 0x3C7DE,
        38: 0x3C811,
        39: 0x3C844,
        40: 0x3C877,
        41: 0x3C8AA,
        42: 0x3C8DD,
        43: 0x3C910,
        44: 0x3C943,
        45: 0x3C976,
    }
    for bank, address in right_addresses.items():
        replacement = bank + 16
        expected = 110 if bank <= 34 else 111 if bank <= 38 else 112 if bank <= 42 else 113
        patch_u8(address + 1, expected, replacement)

    # Re-space all original Bank columns, narrow the buttons and align AUTO
    # SAVE with column 1 so five columns fit before the preview area.
    for index, address in enumerate(BANK_X_OPERAND_ADDRESSES):
        expected = ORIGINAL_BANK_COLUMN_X[index // 15]
        patch_u8(address, expected, BANK_COLUMN_X[index // 15])
    for address in BANK_WIDTH_OPERAND_ADDRESSES:
        patch_u8(address, 30, BANK_BUTTON_WIDTH)
    patch_u8(0x3C994, ORIGINAL_BANK_COLUMN_X[0], BANK_COLUMN_X[0])

    # The original bottom rows now reach Banks 88-90 instead of AUTO SAVE.
    patch_u8(0x3C390 + 1, 46, 88)
    patch_u8(0x3C677 + 1, 46, 89)
    patch_u8(0x3C972 + 1, 46, 90)

    # Relocate AUTO SAVE itself outside the normal Bank range.
    patch_u16(0x3C996, 530, 680)
    patch_u8(0x3C9A2 + 1, 15, 20)
    patch_u8(0x3C9AD + 1, 46, AUTO_SAVE_COMMAND)
    patch_u8(0x3C9B2 + 1, 46, AUTO_SAVE_COMMAND)

    # Raise every normal-save upper bound from s360 to s864. The unreachable
    # s593..s664 range remains reserved for the text-jump patch.
    limit_addresses = (0x91106, 0x911D8, 0x91233, 0x91300, 0x913A0, 0x91701)
    for address in limit_addresses:
        patch_u16(address, 361, SLOT_LIMIT + 1)

    result = bytearray(source[:end] + code + source[end:])
    struct.pack_into("<I", result, 0, end + len(code))
    for address, replacement in edits:
        result[address:address + len(replacement)] = replacement
    return bytes(result), edits, labels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = args.input.read_bytes()
    result, edits, labels = build(source)
    args.output.write_bytes(result)
    print(f"output: {args.output}")
    print(f"size: {len(result)}")
    print(f"sha256: {hashlib.sha256(result).hexdigest()}")
    print(f"new code start: 0x{min(labels.values()):X}")
    print(f"edits: {len(edits) + len(labels) * 0}")


if __name__ == "__main__":
    main()

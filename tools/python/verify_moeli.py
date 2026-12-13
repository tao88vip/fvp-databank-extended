import argparse
import hashlib
import struct
from pathlib import Path


DATABANK_ONLY_SHA256 = "8d44458df2bc73ef46de164686d2badb1ac4fb15ce8ca336ed6e24b76cf6c879"
WITH_TEXT_JUMP_SHA256 = "bc0f40ed3cd5a62417165e1e096353b1b7dd2732c4e3d36263143fbc1ad3f514"
NEW_BANKS_START = 0x4C4E4E
TEXT_JUMP_START = 5005830
TEXT_JUMP_SHA256 = "907d8747858321f32ea21acfd689c5326ad24a2e9c1b9d2211a512851488e5b1"
BANK_COLUMN_X = (30, 62, 94, 126, 158)
BANK_BUTTON_WIDTH = 30
BANK_ROW_PITCH = 30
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
        raise RuntimeError("button layout does not cover every bank")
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
    down = POSITION_TO_BANK.get((column, row + 1), 99)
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


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def immediate8(data, position):
    require(data[position] == 0x0C, f"expected push_i8 at 0x{position:X}")
    return data[position + 1]


def immediate16(data, position):
    require(data[position] == 0x0B, f"expected push_i16 at 0x{position:X}")
    return struct.unpack_from("<H", data, position + 1)[0]


def validate_button(data, position, bank, x, y, up, down, left, right):
    require(immediate8(data, position) == 3, f"button type mismatch at bank {bank}")
    require(immediate8(data, position + 2) == 0, "button subtype mismatch")
    require(immediate16(data, position + 4) == 2501, "button texture mismatch")
    require(immediate16(data, position + 7) == x, f"button x mismatch at bank {bank}")
    require(immediate16(data, position + 10) == y, f"button y mismatch at bank {bank}")
    expected_uv_x, expected_uv_y = bank_uv(bank)
    require(immediate16(data, position + 13) == expected_uv_x, f"button UV mismatch at bank {bank}")
    require(immediate16(data, position + 16) == expected_uv_y, f"button UV-Y mismatch at bank {bank}")
    require(immediate8(data, position + 19) == BANK_BUTTON_WIDTH, "button width mismatch")
    require(immediate8(data, position + 21) == 25, "button height mismatch")
    require(immediate8(data, position + 23) == up, f"up-nav mismatch at bank {bank}")
    require(immediate8(data, position + 25) == down, f"down-nav mismatch at bank {bank}")
    require(immediate8(data, position + 27) == left, f"left-nav mismatch at bank {bank}")
    require(immediate8(data, position + 29) == right, f"right-nav mismatch at bank {bank}")

    # Four navigation parameters, then the fixed hit-priority value 500.
    require(immediate16(data, position + 31) == 500, "button priority mismatch")
    bank_position = position + 34
    require(data[bank_position] == 0x0C, f"bank push missing at bank {bank}")
    registered_bank = data[bank_position + 1]
    require(registered_bank == bank, f"bank number mismatch at bank {bank}")

    # Fixed tail of one registration: push_global, push bank, five nil, call.
    tail = bank_position + 2
    require(data[tail : tail + 3] == bytes((0x0F, 0xCD, 0x0D)), "bank page argument mismatch")
    require(
        data[tail + 3] == 0x0C and data[tail + 4] == registered_bank,
        "bank state argument mismatch",
    )
    require(data[tail + 5 : tail + 10] == b"\x08" * 5, "nil argument mismatch")
    require(data[tail + 10] == 0x02, "button call mismatch")
    return position + 51


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("hcb", type=Path)
    parser.add_argument("--with-text-jump", action="store_true")
    args = parser.parse_args()
    data = args.hcb.read_bytes()

    expected_sha256 = WITH_TEXT_JUMP_SHA256 if args.with_text_jump else DATABANK_ONLY_SHA256
    require(hashlib.sha256(data).hexdigest() == expected_sha256, "HCB hash mismatch")

    jump_op = data[0x3C0C3]
    jump_target = struct.unpack_from("<I", data, 0x3C0C4)[0]
    require(jump_op == 0x06 and jump_target == NEW_BANKS_START, "new-bank hook mismatch")

    map_hook = struct.unpack_from("<I", data, 0x90E40)[0]
    require(data[0x90E3F] == 0x06, "bank-page hook opcode mismatch")
    require(data[map_hook : map_hook + 7] == bytes.fromhex("16 00 10 00 0c 63 22"), "bank-page save-local mismatch")
    require(data[map_hook + 7] == 0x07, "bank-page compare branch mismatch")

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
        expected = bank + 16
        require(immediate8(data, address) == expected, f"right-nav mismatch at bank {bank}")

    for address, expected in ((0x3C390, 88), (0x3C677, 89), (0x3C972, 90)):
        require(immediate8(data, address) == expected, f"bottom down-nav mismatch at 0x{address:X}")

    for index, address in enumerate(BANK_X_OPERAND_ADDRESSES):
        require(
            data[address] == BANK_COLUMN_X[index // 15],
            f"Bank column x mismatch for bank {index + 1}",
        )
    for index, address in enumerate(BANK_WIDTH_OPERAND_ADDRESSES):
        require(
            data[address] == BANK_BUTTON_WIDTH,
            f"Bank width mismatch for bank {index + 1}",
        )
    require(data[0x3C994] == BANK_COLUMN_X[0], "AUTO SAVE x mismatch")
    require(immediate16(data, 0x3C995) == 680, "AUTO SAVE y mismatch")

    require(immediate8(data, 0x3C9A2) == 20, "AUTO SAVE up-nav mismatch")
    require(immediate8(data, 0x3C9AD) == 99, "AUTO SAVE command mismatch")
    require(immediate8(data, 0x3C9B2) == 99, "AUTO SAVE command mismatch")

    for address in (0x91106, 0x911D8, 0x91233, 0x91300, 0x913A0, 0x91701):
        require(immediate16(data, address - 1) == 865, f"slot limit mismatch at 0x{address:X}")

    seen_banks = []
    position = NEW_BANKS_START
    for expected_bank in BUTTON_ORDER:
        x, y, _, _ = BUTTON_LAYOUT[expected_bank]
        up, down, left, right = button_navigation(expected_bank)
        position = validate_button(
            data,
            position,
            expected_bank,
            x,
            y,
            up,
            down,
            left,
            right,
        )
        seen_banks.append(expected_bank)

    require(seen_banks == list(BUTTON_ORDER), "new bank registration set mismatch")
    if args.with_text_jump:
        require(position < TEXT_JUMP_START, "button registrations overlap text-jump code")
        tail = data[TEXT_JUMP_START:]
        require(
            hashlib.sha256(tail).hexdigest() == TEXT_JUMP_SHA256,
            "text-jump code changed",
        )
    else:
        require(position < len(data), "button registrations exceed HCB")

    print(f"hcb_sha256={expected_sha256}")
    print("bank_order=1..45,47..74,84..108")
    print("display=original_bank_numbers")
    print("columns=20,20,20,21,17")
    print("right_nav=PASS")
    print("bottom_nav=PASS")
    print("auto_save=PASS")
    print("slot_limit=864")
    print("auto_save_slots=361..368")
    print(f"bank_columns_x={BANK_COLUMN_X}")
    print("button_geometry=PASS")
    print(f"variant={'with-text-jump' if args.with_text_jump else 'databank-only'}")
    print("variant_check=PASS")


if __name__ == "__main__":
    main()

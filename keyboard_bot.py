from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.types import KeyboardButton, InlineKeyboardButton
from FunctionsBot import commands


MENU_LABELS = {
    "start":   "Start the bot",
    "help":    "Help me",
    "about":   "About it",
    "search":  "Search brawlers",
    "updates": "Update of the game",
    "change":  "Change brawler data",
}


EDITABLE_FIELDS = {
    "name":          "Name",
    "rarity":        "Rarity",
    "hp":            "HP",
    "attack_damage": "Attack Damage",
    "super_damage":  "Super Damage",
    "mechanics":     "Mechanics",
    "hypercharge":   "Hypercharge",
    "note":          "Note",
}


PAGE_SIZE = 20

_BOLD_MAP = {}
for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
    _BOLD_MAP[c] = chr(0x1D400 + i)
for i, c in enumerate("abcdefghijklmnopqrstuvwxyz"):
    _BOLD_MAP[c] = chr(0x1D41A + i)
for i, c in enumerate("0123456789"):
    _BOLD_MAP[c] = chr(0x1D7CE + i)


def to_bold(text: str) -> str:
    return "".join(_BOLD_MAP.get(c, c) for c in text)


def create_menu_keyboard():
    builder = ReplyKeyboardBuilder()
    for cmd in commands:
        builder.add(KeyboardButton(text=MENU_LABELS.get(cmd.command, f"/{cmd.command}")))
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


def create_brawlers_keyboard(brawler_names, action="brawler", page: int = 0):
    total = len(brawler_names)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))

    start = page * PAGE_SIZE
    end = start + PAGE_SIZE
    page_items = brawler_names[start:end]

    ROWS = 10
    col1 = page_items[:ROWS]
    col2 = page_items[ROWS:ROWS * 2]

    builder = InlineKeyboardBuilder()
    for i in range(max(len(col1), len(col2))):
        row_buttons = []
        if i < len(col1):
            row_buttons.append(InlineKeyboardButton(text=to_bold(col1[i]), callback_data=f"{action}:{col1[i]}"))
        if i < len(col2):
            row_buttons.append(InlineKeyboardButton(text=to_bold(col2[i]), callback_data=f"{action}:{col2[i]}"))
        builder.row(*row_buttons)


    prev_page = page - 1 if page > 0 else total_pages - 1
    next_page = page + 1 if page < total_pages - 1 else 0

    nav_row = [
        InlineKeyboardButton(text="◀", callback_data=f"page:{action}:{prev_page}"),
        InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="noop"),
        InlineKeyboardButton(text="▶", callback_data=f"page:{action}:{next_page}"),
    ]
    builder.row(*nav_row)

    return builder.as_markup()


def create_fields_keyboard(brawler_name):
    builder = InlineKeyboardBuilder()
    for key, label in EDITABLE_FIELDS.items():
        builder.button(text=label, callback_data=f"field:{brawler_name}:{key}")
    builder.adjust(2)
    return builder.as_markup()
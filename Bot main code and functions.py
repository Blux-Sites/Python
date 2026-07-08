import asyncio
import logging
import sys
import os

from aiogram import Bot, Dispatcher, html, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile, InputMediaPhoto

from FunctionsBot import (
    COMMAND_START, COMMAND_HELP, COMMAND_ABOUT,
    COMMAND_SEARCH, COMMAND_UPDATES, COMMAND_CHANGE,
    commands,
)
from keyboard_bot import (
    create_menu_keyboard,
    create_brawlers_keyboard,
    create_fields_keyboard,
    EDITABLE_FIELDS,
)
from data_bot import (
    get_brawler_names,
    get_brawler_by_name,
    save_search,
    update_brawler_field,
    get_last_edited,
)

from StatesBot import BrawlerSearchState, BrawlerEditState

TOKEN = "8836852031:AAGX4DBmWUn6VIpYZ9Uqp4RROejqQiUmmGQ"
dp = Dispatcher()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPDATE_TEXT = (
    "An automated noodle shop has opened across from Kenji & Kaze’s sushi shop, "
    "catching the interest of their son, Nori. Turmoil ensues!\n\n"
    "These are the most ambitious Seasons we've ever had! Two connected Seasons, "
    "nine eventful weeks, and a story that might change a Brawler… FOREVER!\n\n"
    "Season 1 and Season 2 are tied together by a single unfolding story, weaving "
    "animations, Powers, game modes, events, tie-in Skins, and more! Season 1, called "
    "NanoNoodles, features NanoDrops containing NanoPowers, while Season 2, called "
    "Windstock features Smoothie Drops containing Fusions."
)


@dp.message(COMMAND_START)
async def cmd_start(message: Message) -> None:
    await message.answer(
        f"Hello, {html.bold(message.from_user.full_name)}!",
        reply_markup=create_menu_keyboard(),
    )


@dp.message(lambda m: m.text and "Start the bot" in m.text)
async def btn_start(message: Message) -> None:
    await cmd_start(message)


@dp.message(COMMAND_HELP)
async def cmd_help(message: Message) -> None:
    await message.answer(
        "Use functions to search info about brawlers.\n"
        "/search - browse all brawlers\n"
        "/change - edit brawler data (example: /change Alli hp)"
    )


@dp.message(lambda m: m.text and "Help me" in m.text)
async def btn_help(message: Message) -> None:
    await cmd_help(message)


@dp.message(COMMAND_ABOUT)
async def cmd_about(message: Message) -> None:
    await message.answer("This bot is created for searching info about brawlers.")


@dp.message(lambda m: m.text and "About it" in m.text)
async def btn_about(message: Message) -> None:
    await cmd_about(message)


@dp.message(COMMAND_SEARCH)
async def cmd_search(message: Message) -> None:
    await message.answer(
        "Choose a brawler to see their info:",
        reply_markup=create_brawlers_keyboard(get_brawler_names(), action="brawler", page=0),
    )


@dp.message(lambda m: m.text and "Search brawlers" in m.text)
async def btn_search(message: Message) -> None:
    await cmd_search(message)


@dp.message(COMMAND_UPDATES)
async def cmd_updates(message: Message) -> None:
    img1 = os.path.join(BASE_DIR, "unnamed.webp")
    img2 = os.path.join(BASE_DIR, "unnamed_1.webp")

    for p in (img1, img2):
        if not os.path.isfile(p):
            await message.answer(f"Missing file: {p}")
            return

    await message.answer_media_group([
        InputMediaPhoto(media=FSInputFile(img1)),
        InputMediaPhoto(media=FSInputFile(img2)),
    ])
    await message.answer(UPDATE_TEXT)


@dp.message(lambda m: m.text and "Update of the game" in m.text)
async def btn_updates(message: Message) -> None:
    await cmd_updates(message)


@dp.message(COMMAND_CHANGE)
async def cmd_change(message: Message, state: FSMContext) -> None:
    await state.clear()
    parts = (message.text or "").split(maxsplit=2)[1:]

    if not parts:
        last = get_last_edited()
        if last is not None:
            info = (
                f"Last changed brawler:\n"
                f"<b>{last.name}</b> ({last.rarity})\n"
                f"HP: {last.hp}\n"
                f"Attack Damage: {last.attack_damage}\n"
                f"Super Damage: {last.super_damage}\n"
                f"Mechanics: <i>{last.mechanics}</i>\n"
                f"Hypercharge: <i>{last.hypercharge}</i>"
            )
            if last.note:
                info += f"\nNote: {last.note}"
            await message.answer(info)
        else:
            await message.answer("No brawler has been changed yet.")

        await state.set_state(BrawlerEditState.waiting_for_target)
        await message.answer(
            "Now write the brawler name and the field you want to change.\n"
            "Format: name, field\n"
            "Example: Alli, hp\n"
            f"Allowed fields ONLY: {', '.join(EDITABLE_FIELDS)}"
        )
        return

    brawler = get_brawler_by_name(parts[0])
    if brawler is None:
        await message.answer(f"Brawler '{parts[0]}' not found.")
        return

    if len(parts) == 1:
        await state.update_data(selected_brawler=brawler.name)
        await state.set_state(BrawlerEditState.choosing_field)
        await message.answer(
            f"Choose which field of <b>{brawler.name}</b> to change:",
            reply_markup=create_fields_keyboard(brawler.name),
        )
        return

    field = parts[1].lower()
    if field not in EDITABLE_FIELDS:
        await message.answer(
            f"Unknown field '{field}'.\nAllowed: {', '.join(EDITABLE_FIELDS)}"
        )
        return

    await state.update_data(selected_brawler=brawler.name, selected_field=field)
    await state.set_state(BrawlerEditState.waiting_for_value)
    await message.answer(
        f"Send the new value for <b>{brawler.name}</b> -> <b>{EDITABLE_FIELDS[field]}</b>:"
    )


@dp.message(lambda m: m.text and "Change brawler data" in m.text)
async def btn_change(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(BrawlerEditState.choosing_brawler)
    await message.answer(
        "Choose a brawler to edit:",
        reply_markup=create_brawlers_keyboard(get_brawler_names(), action="edit", page=0),
    )


@dp.message(BrawlerEditState.waiting_for_target)
async def receive_target(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if "," in text:
        parts = [p.strip() for p in text.split(",", 1) if p.strip()]
    else:
        parts = text.rsplit(maxsplit=1)
    if len(parts) < 2:
        await message.answer(
            "Please write both brawler and field. Example: Alli, hp\n"
            f"Allowed fields ONLY: {', '.join(EDITABLE_FIELDS)}"
        )
        return

    brawler_name, field = parts[0], parts[1].lower()
    brawler = get_brawler_by_name(brawler_name)
    if brawler is None:
        await message.answer(f"Brawler '{brawler_name}' not found. Try again:")
        return
    if field not in EDITABLE_FIELDS:
        await message.answer(
            f"'{field}' is not allowed.\n"
            f"You can ONLY use these fields: {', '.join(EDITABLE_FIELDS)}\n"
            "Try again (format: name, field):"
        )
        return

    await state.update_data(selected_brawler=brawler.name, selected_field=field)
    await state.set_state(BrawlerEditState.waiting_for_value)
    await message.answer(
        f"Send the new value for <b>{brawler.name}</b> -> <b>{EDITABLE_FIELDS[field]}</b>:"
    )



@dp.callback_query(F.data.startswith("page:"))
async def paginate_brawlers(callback: CallbackQuery) -> None:
    await callback.answer()
    try:
        _, action, page_str = callback.data.split(":", 2)
        page = int(page_str)
    except ValueError:
        return

    await callback.message.edit_reply_markup(
        reply_markup=create_brawlers_keyboard(
            get_brawler_names(), action=action, page=page
        )
    )


@dp.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery) -> None:
    await callback.answer()




@dp.callback_query(F.data.startswith("edit:"))
async def edit_pick_brawler(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    name = callback.data.split(":", 1)[1]
    brawler = get_brawler_by_name(name)
    if brawler is None:
        await callback.message.answer("Brawler not found.")
        await state.clear()
        return

    await state.update_data(selected_brawler=brawler.name)
    await state.set_state(BrawlerEditState.choosing_field)
    await callback.message.answer(
        f"Choose which field of <b>{brawler.name}</b> to change:",
        reply_markup=create_fields_keyboard(brawler.name),
    )


@dp.callback_query(F.data.startswith("field:"))
async def edit_pick_field(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    _, brawler_name, field = callback.data.split(":", 2)
    if field not in EDITABLE_FIELDS:
        await callback.message.answer("Unknown field.")
        return

    await state.update_data(selected_brawler=brawler_name, selected_field=field)
    await state.set_state(BrawlerEditState.waiting_for_value)
    await callback.message.answer(
        f"Send the new value for <b>{brawler_name}</b> -> <b>{EDITABLE_FIELDS[field]}</b>:"
    )


@dp.message(BrawlerEditState.waiting_for_value)
async def receive_new_value(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    brawler_name = data.get("selected_brawler")
    field = data.get("selected_field")
    new_value = (message.text or "").strip()

    if not brawler_name or not field:
        await message.answer("Missing context. Start again with /change.")
        await state.clear()
        return
    if not new_value:
        await message.answer("Value can't be empty. Send the new value:")
        return

    updated = update_brawler_field(brawler_name, field, new_value)
    if updated is None:
        await message.answer(f"Could not update. '{brawler_name}' not found.")
        await state.clear()
        return

    await message.answer(
        f"Updated <b>{updated.name}</b> -> <b>{EDITABLE_FIELDS[field]}</b>:\n"
        f"<i>{getattr(updated, field)}</i>"
    )
    await state.clear()


@dp.callback_query(F.data.startswith("brawler:"))
async def show_brawler(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    name = callback.data.split(":", 1)[1]
    brawler = get_brawler_by_name(name)
    if brawler is None:
        await callback.message.answer("Brawler not found.")
        return

    text = (
        f"<b>{brawler.name}</b> ({brawler.rarity})\n"
        f"HP: {brawler.hp}\n"
        f"Attack Damage: {brawler.attack_damage}\n"
        f"Super Damage: {brawler.super_damage}\n\n"
        f"Mechanics: <i>{brawler.mechanics}</i>\n\n"
        f"Hypercharge: <i>{brawler.hypercharge}</i>"
    )
    if brawler.note:
        text += f"\n\nNote: {brawler.note}"

    await callback.message.answer(text)
    await state.update_data(selected_brawler=name)
    await state.set_state(BrawlerSearchState.waiting_for_name)


@dp.message(BrawlerSearchState.waiting_for_name)
async def receive_user_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    brawler_name = data.get("selected_brawler", "unknown")
    user_name = (message.text or "").strip() or message.from_user.full_name

    save_search(brawler_name, user_name)
    await message.answer(f"Saved! Thanks, {html.bold(user_name)}.")
    await state.clear()


async def main() -> None:
    bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    await bot.set_my_commands(commands)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())

from aiogram.filters import Command, CommandStart
from aiogram.types.bot_command import BotCommand

COMMAND_START = CommandStart()
COMMAND_HELP = Command("help")
COMMAND_ABOUT = Command("about")
COMMAND_SEARCH = Command("search")
COMMAND_UPDATES = Command("updates")
COMMAND_CHANGE = Command("change")

commands = [
    BotCommand(command="start",   description="Start the bot"),
    BotCommand(command="help",    description="Show help"),
    BotCommand(command="about",   description="About this bot"),
    BotCommand(command="search",  description="Search brawlers"),
    BotCommand(command="updates", description="Show game updates"),
    BotCommand(command="change",  description="Change a brawler's data"),
]

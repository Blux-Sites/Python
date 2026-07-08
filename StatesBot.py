from aiogram.fsm.state import State, StatesGroup


class BrawlerSearchState(StatesGroup):
    waiting_for_name = State()


class BrawlerEditState(StatesGroup):
    waiting_for_target = State()
    choosing_brawler = State()
    choosing_field = State()
    waiting_for_value = State()

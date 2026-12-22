from aiogram.fsm.state import State, StatesGroup


class WishStates(StatesGroup):
    choosing_category = State()


class CategoryStates(StatesGroup):
    adding_name = State()
    renaming_name = State()

from aiogram.fsm.state import State, StatesGroup


class MyStates(StatesGroup):
    """
    Класс состояний конечного автомата (FSM) для управления этапами ввода пользователя
    """

    make_echo = State()
    type = State()
    name = State()
    rating = State()
    low_budget_movie = State()
    high_budget_movie = State()
    sort = State()
    genre = State()
    amount = State()
    date = State()

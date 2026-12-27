from aiogram.fsm.state import State, StatesGroup

CITIES = [
    "Երևան",
    "Գյումրի",
    "Վանաձոր",
    "Էջմիածին",
    "Աբովյան",
    "Կապան",
    "Հրազդան",
    "Արմավիր",
]

PACKAGE_SIZES = ("1E", "2E")


class TopupStates(StatesGroup):
    waiting_amount_usd = State()


class AdminProductStates(StatesGroup):
    title = State()
    price_usd = State()
    photo = State()
    edit_photo_id = State()
    edit_photo_file = State()

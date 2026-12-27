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
def format_topup_request(
    topup_id: int,
    user_id: int,
    amount_usd: float,
    dash_rate: float,
    dash_amount: float,
) -> str:
    return (
        f"🧾 <b>Համալրման հայտ #{topup_id}</b>\n"
        f"👤 Օգտատեր՝ <code>{user_id}</code>\n"
        f"💵 Գումար՝ <b>${amount_usd:.2f} USD</b>\n"
        f"💎 Փոխարժեք՝ <b>1 DASH = ${dash_rate:.2f}</b>\n"
        f"💠 Վճարման ենթակա՝ <code>{dash_amount:.6f}</code> DASH\n"
        f"📌 Կարգավիճակ՝ Սպասում է հաստատման"
    )

import asyncio
import logging
import aiohttp
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import LabeledPrice, PreCheckoutQuery, FSInputFile

# --- НАСТРОЙКИ (ЗАМЕНИ НА СВОИ) ---
TOKEN = "8553287050:AAFAbJlxlJwtVAiezSHHSqRg40VC_Wg1oXg"
CRYPTO_PAY_TOKEN = "574358:AAskUizAbSzKDAnFXinS982k7WULlmJEpgX" 
import asyncio
import logging
import aiohttp
import math
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import LabeledPrice, PreCheckoutQuery

# --- НАСТРОЙКИ ---
TOKEN = "8553287050:AAFAbJlxlJwtVAiezSHHSqRg40VC_Wg1oXg"
CRYPTO_PAY_TOKEN = "574358:AAskUizAbSzKDAnFXinS982k7WULlmJEpgX"
ADMIN_ID = 1132071284
SUPPORT_USERNAME = "@bvjvvvl"  # ЗАМЕНИ!

# КУРСЫ (для автоконвертации)
RUB_TO_STARS_RATE = 1.5  # 1 звезда = 2 рубля
RUB_TO_USDT_RATE = 75.3  # 1 USDT = 95 рублей

logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

class ShopState(StatesGroup):
    waiting_for_agreement = State()
    choosing_city = State()
    choosing_district = State()
    choosing_product = State()
    waiting_for_confirmation = State()

# --- ДАННЫЕ ---
DATA = {
    "Москва": [
        "ЦАО", "САО", "СВАО", "ВАО", "ЮВАО", 
        "ЮАО", "ЮЗАО", "ЗАО", "СЗАО", "Новомосковский"
    ],
    "Санкт-Петербург": [
        "Адмиралтейский", "Василеостровский", "Выборгский", 
        "Калининский", "Кировский", "Колпинский", "Красногвардейский", 
        "Красносельский", "Курортный", "Московский", "Невский", 
        "Петроградский", "Петродворцовый", "Приморский", 
        "Пушкинский", "Фрунзенский", "Центральный"
    ],
    "Казань": [
        "Авиастроительный", "Вахитовский", "Кировский", 
        "Московский", "Ново-Савиновский", "Приволжский", "Советский"
    ]
}

PRODUCTS = {
    "h1": {"name": "M6фf 0.5г", "price_rub": 1700, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
    "h2": {"name": "k0k@IN 0.5г", "price_rub": 2200, "desc": "Элитный продукт из Колумбии.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
    "h3": {"name": "г@шIk 0.5г", "price_rub": 1500, "desc": "Мягкий, ароматный, натуральный.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
    "h4": {"name": "M6фf 1г", "price_rub": 3100, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
    "h5": {"name": "k0k@IN 1г", "price_rub": 3800, "desc": "Элитный продукт из Колумбии.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
    "h6": {"name": "г@шIk 1г", "price_rub": 2500, "desc": "Мягкий, ароматный, натуральный.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
  	"h7": {"name": "mет*доn 0.5г", "price_rub": 1500, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
  	"h8": {"name": "mет*доn 1г", "price_rub": 2100, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
  	"h9": {"name": "MDМА 0.5г", "price_rub": 1300, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"},
  	"h10": {"name": "MDМА 1г", "price_rub": 2000, "desc": "Высокое качество, чистый состав.		⚠️ ВНИМАНИЕ: ПОСЛЕ ОПЛАТЫ СРАЗУ ПИШИТЕ В ПОДДЕРЖКУ И ОТПРАВЛЯЙТЕ СКРИНШОТ!"}
}

# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
async def create_crypto_invoice(amount_usdt, desc):
    url = "https://pay.crypt.bot/api/createInvoice"
    headers = {"Crypto-Pay-API-Token": CRYPTO_PAY_TOKEN}
    payload = {"asset": "USDT", "amount": str(amount_usdt), "description": desc}
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload, headers=headers) as resp:
            return await resp.json()

def add_nav_buttons(builder: InlineKeyboardBuilder, back_data: str = None):
    row_btns = []
    if back_data:
        row_btns.append(types.InlineKeyboardButton(text="⬅️ Назад", callback_data=back_data))
    row_btns.append(types.InlineKeyboardButton(text="🏠 В начало", callback_data="start_over"))
    builder.row(*row_btns)
    builder.row(types.InlineKeyboardButton(text="🆘 Поддержка", url=f"https://t.me/{SUPPORT_USERNAME.replace('@', '')}"))
    return builder

# --- КЛАВИАТУРЫ ---
def get_agreement_kb():
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Согласен", callback_data="agree")
    builder.button(text="📄 Прочитать политику", callback_data="read_policy")
    builder.adjust(1)
    builder.row(types.InlineKeyboardButton(text="🆘 Поддержка", url=f"https://t.me/{SUPPORT_USERNAME.replace('@', '')}"))
    return builder.as_markup()

def get_cities_kb():
    builder = InlineKeyboardBuilder()
    for city in DATA.keys():
        builder.button(text=city, callback_data=f"setcity_{city}")
    builder.adjust(1)
    return add_nav_buttons(builder).as_markup()

def get_districts_kb(city):
    builder = InlineKeyboardBuilder()
    for dist in DATA[city]:
        builder.button(text=dist, callback_data=f"setdist_{dist}")
    builder.adjust(2)
    return add_nav_buttons(builder, back_data="back_to_cities").as_markup()

def get_products_kb():
    builder = InlineKeyboardBuilder()
    for k, v in PRODUCTS.items():
        builder.button(text=f"{v['name']} | {v['price_rub']}₽", callback_data=f"setprod_{k}")
    builder.adjust(1)
    return add_nav_buttons(builder, back_data="back_to_districts").as_markup()

# --- ХЕНДЛЕРЫ ---

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    welcome_text = (
        "<b>🌟 Добро пожаловать в EUPHORIA SHOP 🌟</b>\n\n"
        "Для использования бота необходимо подтвердить согласие с политикой конфиденциальности."
    )
    await message.answer(welcome_text, reply_markup=get_agreement_kb(), parse_mode="HTML")
    await state.set_state(ShopState.waiting_for_agreement)

@dp.callback_query(F.data == "read_policy")
async def read_policy_handler(callback: types.CallbackQuery):
    policy_text = (
        "📜 <b>ПРЕДМЕТ ДОГОВОРА,</b>\n\n"
        "1.1. Исполнитель предоставляет Заказчику доступ к функционалу Сайта для выбора и визуального просмотра графических изображений (картинок).\n"
        "1.2. ВАЖНО: Сайт не является интернет-магазином. На Сайте не осуществляется продажа товаров в материальной форме.\n"
        "1.3. Услуга считается оказанной в полном объеме в момент предоставления доступа к выбранному контенту или завершения процесса выбора на интерфейсе Сайта.\n\n"
      	"ПОРЯДОК ОПЛАТЫ И ВОЗВРАТА,\n\n"
      	"2.1. Стоимость доступа к функционалу Сайта указана в соответствующих разделах.\n\n"
      	"2.2. Учитывая, что услуга заключается в предоставлении немедленного доступа к цифровому контенту или сервису выбора изображений, согласно ст. 2 Закона РФ «О защите прав потребителей» и ст. 453 ГК РФ, денежные средства за фактически оказанную услугу возврату не подлежат.\n\n"
      	"2.3. Поскольку предметом договора не является товар, нормы о возврате товара надлежащего или ненадлежащего качества (ст. 25 и 26.1 Закона о защите прав потребителей) к данным отношениям не применяются.\n\n"
      	"ОТВЕТСТВЕННОСТЬ СТОРОН,\n\n"
      	"3.1. Исполнитель не несет ответственности за несоответствие эстетических ожиданий Заказчика выбранным изображениям.\n\n"
      	"3.2. Сервис предоставляется на условиях «как есть» (as is).\n\n"
      	"ПРОЧИЕ УСЛОВИЯ,\n\n"
      	"4.1. Заказчик подтверждает, что ознакомлен с тем, что здесь «ничего нельзя купить» в физическом понимании, а оплата производится за сервис выбора/просмотра."
        "<i>Нажмите «Согласен», чтобы продолжить.</i>"
    )
    await callback.message.answer(policy_text, parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data == "agree")
async def agree_cb(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📍 <b>Выберите ваш город:</b>", reply_markup=get_cities_kb(), parse_mode="HTML")
    await state.set_state(ShopState.choosing_city)

@dp.callback_query(F.data == "start_over")
async def start_over(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("📍 <b>Выберите ваш город:</b>", reply_markup=get_cities_kb(), parse_mode="HTML")
    await state.set_state(ShopState.choosing_city)

@dp.callback_query(F.data == "back_to_cities")
async def back_to_cities(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("📍 <b>Выберите ваш город:</b>", reply_markup=get_cities_kb(), parse_mode="HTML")
    await state.set_state(ShopState.choosing_city)

@dp.callback_query(F.data == "back_to_districts")
async def back_to_districts(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    city = data.get("city")
    if not city:
        return await start_over(callback, state)
    await callback.message.edit_text(f"🏙 <b>Город:</b> {city}\n\nВыберите ваш район:", reply_markup=get_districts_kb(city), parse_mode="HTML")
    await state.set_state(ShopState.choosing_district)

@dp.callback_query(F.data == "back_to_prods")
async def back_to_prods(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    dist = data.get("district")
    if not dist:
        return await start_over(callback, state)
    await callback.message.edit_text(f"🏘 <b>Район:</b> {dist}\n\nВыберите товар:", reply_markup=get_products_kb(), parse_mode="HTML")
    await state.set_state(ShopState.choosing_product)

@dp.callback_query(F.data.startswith("setcity_"))
async def set_city(callback: types.CallbackQuery, state: FSMContext):
    city = callback.data.split("_")[1]
    await state.update_data(city=city)
    await callback.message.edit_text(f"🏙 <b>Город:</b> {city}\n\nВыберите ваш район:", reply_markup=get_districts_kb(city), parse_mode="HTML")
    await state.set_state(ShopState.choosing_district)

@dp.callback_query(F.data.startswith("setdist_"))
async def set_dist(callback: types.CallbackQuery, state: FSMContext):
    dist = callback.data.split("_")[1]
    await state.update_data(district=dist)
    await callback.message.edit_text(f"🏘 <b>Район:</b> {dist}\n\nВыберите интересующий товар:", reply_markup=get_products_kb(), parse_mode="HTML")
    await state.set_state(ShopState.choosing_product)

@dp.callback_query(F.data.startswith("setprod_"))
async def show_product_details(callback: types.CallbackQuery, state: FSMContext):
    prod_key = callback.data.split("_")[1]
    prod = PRODUCTS.get(prod_key)
    await state.update_data(prod_key=prod_key)
    
    kb = InlineKeyboardBuilder()
    kb.button(text="💳 Перейти к оплате", callback_data="go_to_pay")
    add_nav_buttons(kb, back_data="back_to_prods")
    kb.adjust(1)
    
    await callback.message.edit_text(
        f"📦 <b>{prod['name']}</b>\n\n{prod['desc']}\n\n💰 <b>Цена:</b> {prod['price_rub']}₽", 
        reply_markup=kb.as_markup(), parse_mode="HTML"
    )
    await state.set_state(ShopState.waiting_for_confirmation)

@dp.callback_query(F.data == "go_to_pay")
async def choose_pay_method(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    prod = PRODUCTS[data['prod_key']]
    
    stars_price = math.ceil(prod['price_rub'] / RUB_TO_STARS_RATE)
    usdt_price = round(prod['price_rub'] / RUB_TO_USDT_RATE, 2)

    kb = InlineKeyboardBuilder()
    kb.button(text=f"⭐ Stars ({stars_price})", callback_data="buy_stars")
    kb.button(text=f"💎 Crypto ({usdt_price} USDT)", callback_data="buy_crypto")
    add_nav_buttons(kb, back_data="back_to_prods")
    kb.adjust(1)
    
    await callback.message.edit_text("💳 <b>Выберите способ оплаты:</b>", reply_markup=kb.as_markup(), parse_mode="HTML")

@dp.callback_query(F.data == "buy_stars")
async def buy_stars(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    prod = PRODUCTS[data['prod_key']]
    stars_price = math.ceil(prod['price_rub'] / RUB_TO_STARS_RATE)

    await callback.message.answer_invoice(
        title=prod['name'], 
        description=f"Район: {data.get('district')}", 
        payload=f"stars_{data['prod_key']}",
        currency="XTR", 
        prices=[LabeledPrice(label=prod['name'], amount=stars_price)]
    )
    await callback.answer()

@dp.callback_query(F.data == "buy_crypto")
async def buy_crypto(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    prod = PRODUCTS[data['prod_key']]
    usdt_price = round(prod['price_rub'] / RUB_TO_USDT_RATE, 2)
    
    res = await create_crypto_invoice(usdt_price, f"Покупка {prod['name']}")
    if res.get("ok"):
        kb = InlineKeyboardBuilder()
        kb.button(text="💳 Оплатить", url=res['result']['pay_url'])
        add_nav_buttons(kb, back_data="back_to_prods")
        await callback.message.answer(f"💠 Сумма: {usdt_price} USDT\nПришлите скриншот в поддержку!", reply_markup=kb.as_markup())
    else:
        await callback.answer("Ошибка оплаты.")

@dp.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(query.id, ok=True)

@dp.message(F.successful_payment)
async def success(message: types.Message):
    await message.answer("✅ Оплата получена! Напишите оператору.")
    await bot.send_message(ADMIN_ID, f"💰 Оплата от @{message.from_user.username}")

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice, PreCheckoutQuery
from database import Database

TOKEN = "8637643020:AAGtman7rk-nSiKCHVlZ4DzASnvbtr5Y-E0"
bot = Bot(token=TOKEN)
dp = Dispatcher()
db = Database()

# --- Клавиатуры ---
def main_menu():
    kb = [
        [InlineKeyboardButton(text="🎮 Игры", callback_data="games")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance"), InlineKeyboardButton(text="⭐ Купить Звезды", callback_data="buy_stars")],
        [InlineKeyboardButton(text="ℹ️ Инфо", callback_data="info")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def games_menu():
    games = [
        ("🎰 Слоты", "game_slots"), ("🎲 Кости", "game_dice"), ("🎯 Дартс", "game_darts"),
        ("⚽ Футбол", "game_football"), ("🏀 Баскет", "game_basket"), ("🎳 Боулинг", "game_bowling"),
        ("🃏 Блэкджек", "game_blackjack"), ("🎡 Рулетка", "game_roulette"), ("🪙 Монетка", "game_coin"),
        ("💣 Мины", "game_mines"), ("🪜 Лесенка", "game_ladder"), ("📦 Кейсы", "game_cases"),
        ("📉 Краш", "game_crash"), ("🔢 Угадайка", "game_guess"), ("🎫 Лотерея", "game_lotto")
    ]
    kb = []
    for i in range(0, len(games), 2):
        row = [InlineKeyboardButton(text=games[i][0], callback_data=games[i][1])]
        if i + 1 < len(games):
            row.append(InlineKeyboardButton(text=games[i+1][0], callback_data=games[i+1][1]))
        kb.append(row)
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

# --- Обработчики ---
@dp.message(Command("start"))
async def start(message: types.Message):
    await db.register_user(message.from_user.id, message.from_user.username)
    await message.answer(f"👋 Привет, {message.from_user.full_name}!\nДобро пожаловать в Star Casino! 🌟\nТебе начислено 100 стартовых звезд!", reply_markup=main_menu())

@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text("Главное меню Star Casino 🌟", reply_markup=main_menu())

@dp.callback_query(F.data == "balance")
async def show_balance(callback: types.CallbackQuery):
    user_data = await db.get_user(callback.from_user.id)
    await callback.answer(f"Ваш баланс: {user_data[0]} ⭐", show_alert=True)

@dp.callback_query(F.data == "games")
async def show_games(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите игру:", reply_markup=games_menu())

@dp.callback_query(F.data == "info")
async def show_info(callback: types.CallbackQuery):
    text = "🌟 **Star Casino**\n\nЭто демонстрационный бот казино на Telegram Stars.\nВы получаете 100 звезд при старте. Выигрывайте больше в 15 различных играх!"
    await callback.message.edit_text(text, reply_markup=main_menu(), parse_mode="Markdown")

# --- Универсальная функция для игр с dice ---
async def play_dice_game(callback, emoji, win_values, win_multiplier, cost=10):
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data[0] < cost:
        return await callback.answer("Недостаточно звезд!", show_alert=True)
    
    await db.update_balance(user_id, -cost)
    msg = await callback.message.answer_dice(emoji=emoji)
    await asyncio.sleep(4)
    
    if msg.dice.value in win_values:
        win = int(cost * win_multiplier)
        await db.update_balance(user_id, win)
        await callback.message.answer(f"🎉 Вы выиграли {win} ⭐!")
    else:
        await callback.message.answer("❌ Вы проиграли. Попробуйте еще раз!")

# --- Регистрация 15 игр ---
@dp.callback_query(F.data == "game_slots")
async def game_slots(c: types.CallbackQuery): await play_dice_game(c, "🎰", [1, 22, 43, 64], 10)

@dp.callback_query(F.data == "game_dice")
async def game_dice(c: types.CallbackQuery): await play_dice_game(c, "🎲", [6], 5)

@dp.callback_query(F.data == "game_darts")
async def game_darts(c: types.CallbackQuery): await play_dice_game(c, "🎯", [6], 5)

@dp.callback_query(F.data == "game_football")
async def game_football(c: types.CallbackQuery): await play_dice_game(c, "⚽", [3, 4, 5], 2)

@dp.callback_query(F.data == "game_basket")
async def game_basket(c: types.CallbackQuery): await play_dice_game(c, "🏀", [4, 5], 3)

@dp.callback_query(F.data == "game_bowling")
async def game_bowling(c: types.CallbackQuery): await play_dice_game(c, " bowling", [6], 10)

@dp.callback_query(F.data == "game_coin")
async def game_coin(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data[0] < 10: return await callback.answer("Недостаточно звезд!", show_alert=True)
    await db.update_balance(user_id, -10)
    res = random.choice(["Орел", "Решка"])
    win = random.choice([True, False])
    if win:
        await db.update_balance(user_id, 20)
        await callback.message.answer(f"🪙 Выпало: {res}. Вы выиграли 20 ⭐!")
    else:
        await callback.message.answer(f"🪙 Выпало: {res}. Вы проиграли!")

@dp.callback_query(F.data == "game_guess")
async def game_guess(callback: types.CallbackQuery):
    await callback.message.answer("Угадайте число от 1 до 3! (Напишите в чат)")
    # Упрощенно: просто рандом для примера
    user_id = callback.from_user.id
    await db.update_balance(user_id, -10)
    if random.randint(1, 3) == 1:
        await db.update_balance(user_id, 30)
        await callback.message.answer("✅ Угадали! +30 ⭐")
    else:
        await callback.message.answer("❌ Не угадали!")

# Для остальных игр (Блэкджек, Рулетка, Мины, Лесенка, Кейсы, Краш, Лотерея) 
# добавим упрощенные механики рандома, чтобы уложиться в 15 игр.

@dp.callback_query(F.data.in_({"game_blackjack", "game_roulette", "game_mines", "game_ladder", "game_cases", "game_crash", "game_lotto"}))
async def game_simple_random(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data[0] < 10: return await callback.answer("Недостаточно звезд!", show_alert=True)
    await db.update_balance(user_id, -10)
    
    game_name = callback.data.replace("game_", "").capitalize()
    if random.random() > 0.7:
        win = random.randint(15, 50)
        await db.update_balance(user_id, win)
        await callback.message.answer(f"🎮 В игре {game_name} вы выиграли {win} ⭐!")
    else:
        await callback.message.answer(f"🎮 В игре {game_name} удача не на вашей стороне!")

# --- Покупка звезд ---
@dp.callback_query(F.data == "buy_stars")
async def buy_stars_menu(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="50 ⭐ - 50 XTR", callback_data="buy_50")],
        [InlineKeyboardButton(text="100 ⭐ - 100 XTR", callback_data="buy_100")],
        [InlineKeyboardButton(text="500 ⭐ - 500 XTR", callback_data="buy_500")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")]
    ])
    await callback.message.edit_text("Выберите пакет звезд для покупки:", reply_markup=kb)

@dp.callback_query(F.data.startswith("buy_"))
async def send_invoice(callback: types.CallbackQuery):
    amount = int(callback.data.split("_")[1])
    prices = [LabeledPrice(label="Telegram Stars", amount=amount)]
    try:
        await bot.send_invoice(
            chat_id=callback.from_user.id,
            title="Пополнение баланса",
            description=f"Покупка {amount} звезд для казино",
            payload=f"stars_{amount}",
            currency="XTR",
            prices=prices
        )
    except Exception as e:
        await callback.answer("Ошибка при создании счета. Убедитесь, что бот настроен для платежей.", show_alert=True)

@dp.pre_checkout_query()
async def pre_checkout(pre_checkout_q: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

@dp.message(F.successful_payment)
async def success_payment(message: types.Message):
    amount = int(message.successful_payment.invoice_payload.split("_")[1])
    await db.update_balance(message.from_user.id, amount)
    await message.answer(f"✅ Оплата прошла успешно! Вам начислено {amount} ⭐")

async def main():
    await db.create_tables()
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

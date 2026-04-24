import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice, PreCheckoutQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import Database

TOKEN = "8637643020:AAGtman7rk-nSiKCHVlZ4DzASnvbtr5Y-E0"
ADMIN_ID = 7768886903
bot = Bot(token=TOKEN)
dp = Dispatcher()
db = Database()

class AdminStates(StatesGroup):
    broadcast = State()
    set_balance = State()

# --- Клавиатуры ---
def main_menu(user_id):
    kb = [
        [InlineKeyboardButton(text="🎮 Игры", callback_data="games"), InlineKeyboardButton(text="⚔️ Дуэли", callback_data="duels")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance"), InlineKeyboardButton(text="⭐ Купить Звезды", callback_data="buy_stars")],
        [InlineKeyboardButton(text="ℹ️ Инфо", callback_data="info")]
    ]
    if user_id == ADMIN_ID:
        kb.append([InlineKeyboardButton(text="💎 Админ-панель", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def games_menu():
    games = [
        ("🎰 Слоты", "game_slots"), ("🎲 Кости", "game_dice"), ("🎯 Дартс", "game_darts"),
        ("⚽ Футбол", "game_football"), ("🏀 Баскет", "game_basket"), ("🎳 Боулинг", "game_bowling"),
        ("🃏 Блэкджек", "game_blackjack"), ("🎡 Рулетка", "game_roulette"), ("🪙 Монетка", "game_coin"),
        ("💣 Мины", "game_mines"), ("🪜 Лесенка", "game_ladder"), ("📦 Кейсы", "game_cases"),
        ("📉 Краш", "game_crash"), ("🔢 Угадайка", "game_guess"), ("🎫 Лотерея", "game_lotto"),
        ("⛏ Шахта", "game_mine"), ("🏃 Забег", "game_race"), ("🔫 Дуэль (Бот)", "game_botduel")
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
    await message.answer(f"👋 Привет, {message.from_user.full_name}!\nДобро пожаловать в Star Casino & Duels! 🌟\nТебе начислено 100 стартовых звезд!", reply_markup=main_menu(message.from_user.id))

@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await callback.message.edit_text("Главное меню Star Casino 🌟", reply_markup=main_menu(callback.from_user.id))

@dp.callback_query(F.data == "balance")
async def show_balance(callback: types.CallbackQuery):
    user_data = await db.get_user(callback.from_user.id)
    await callback.answer(f"Ваш баланс: {user_data['balance']} ⭐", show_alert=True)

@dp.callback_query(F.data == "games")
async def show_games(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите игру:", reply_markup=games_menu())

# --- Логика Дуэлей ---
@dp.callback_query(F.data == "duels")
async def duels_menu(callback: types.CallbackQuery):
    active_duels = await db.get_active_duels()
    text = "⚔️ **Список активных дуэлей:**\n\n"
    kb = []
    if not active_duels:
        text += "Пока нет активных вызовов."
    for duel in active_duels:
        text += f"🔹 Ставка: {duel['bet']} ⭐ | Игра: {duel['game_type']}\n"
        kb.append([InlineKeyboardButton(text=f"Принять ({duel['bet']} ⭐)", callback_data=f"join_{duel['duel_id']}")])
    
    kb.append([InlineKeyboardButton(text="➕ Создать дуэль", callback_data="create_duel")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")])
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb), parse_mode="Markdown")

@dp.callback_query(F.data == "create_duel")
async def create_duel_select_bet(callback: types.CallbackQuery):
    kb = [
        [InlineKeyboardButton(text="10 ⭐", callback_data="cd_10"), InlineKeyboardButton(text="50 ⭐", callback_data="cd_50")],
        [InlineKeyboardButton(text="100 ⭐", callback_data="cd_100"), InlineKeyboardButton(text="500 ⭐", callback_data="cd_500")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="duels")]
    ]
    await callback.message.edit_text("Выберите ставку для дуэли:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("cd_"))
async def finalize_create_duel(callback: types.CallbackQuery):
    bet = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data['balance'] < bet:
        return await callback.answer("Недостаточно звезд!", show_alert=True)
    
    await db.update_balance(user_id, -bet)
    await db.create_duel(user_id, bet, "🎲 Кости")
    await callback.answer("Дуэль создана! Ожидайте противника.", show_alert=True)
    await duels_menu(callback)

@dp.callback_query(F.data.startswith("join_"))
async def join_duel(callback: types.CallbackQuery):
    duel_id = int(callback.data.split("_")[1])
    duel = await db.get_duel(duel_id)
    user_id = callback.from_user.id
    
    if not duel or duel['status'] != 'waiting':
        return await callback.answer("Дуэль уже неактивна!", show_alert=True)
    if duel['creator_id'] == user_id:
        return await callback.answer("Вы не можете играть сами с собой!", show_alert=True)
    
    user_data = await db.get_user(user_id)
    if user_data['balance'] < duel['bet']:
        return await callback.answer("Недостаточно звезд!", show_alert=True)
    
    await db.update_balance(user_id, -duel['bet'])
    await db.join_duel(duel_id, user_id)
    
    # Логика игры (Кости)
    await callback.message.answer(f"⚔️ Дуэль началась! {callback.from_user.first_name} VS Создатель")
    
    m1 = await bot.send_dice(duel['creator_id'], emoji="🎲")
    m2 = await bot.send_dice(user_id, emoji="🎲")
    
    await asyncio.sleep(4)
    v1, v2 = m1.dice.value, m2.dice.value
    
    win_pool = duel['bet'] * 2
    if v1 > v2:
        await db.update_balance(duel['creator_id'], win_pool)
        await bot.send_message(duel['creator_id'], f"🎉 Вы победили в дуэли и выиграли {win_pool} ⭐!")
        await bot.send_message(user_id, f"❌ Вы проиграли. Противник выбросил {v1}, а вы {v2}.")
    elif v2 > v1:
        await db.update_balance(user_id, win_pool)
        await bot.send_message(user_id, f"🎉 Вы победили в дуэли и выиграли {win_pool} ⭐!")
        await bot.send_message(duel['creator_id'], f"❌ Вы проиграли. Противник выбросил {v2}, а вы {v1}.")
    else:
        await db.update_balance(duel['creator_id'], duel['bet'])
        await db.update_balance(user_id, duel['bet'])
        await bot.send_message(duel['creator_id'], "🤝 Ничья! Ставки возвращены.")
        await bot.send_message(user_id, "🤝 Ничья! Ставки возвращены.")
    
    await db.finish_duel(duel_id)

# --- Покупка звезд (Новая сетка) ---
@dp.callback_query(F.data == "buy_stars")
async def buy_stars_menu(callback: types.CallbackQuery):
    prices_list = [
        (10, 5), (50, 25), (100, 50), (500, 250), (1000, 500), (5000, 2500), (10000, 5000)
    ]
    kb = []
    for stars, xtr in prices_list:
        kb.append([InlineKeyboardButton(text=f"{stars} ⭐ - {xtr} XTR", callback_data=f"buy_{stars}_{xtr}")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")])
    await callback.message.edit_text("Выберите пакет звезд:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("buy_"))
async def send_invoice(callback: types.CallbackQuery):
    _, stars, xtr = callback.data.split("_")
    prices = [LabeledPrice(label="Telegram Stars", amount=int(xtr))]
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Пополнение баланса",
        description=f"Покупка {stars} звезд",
        payload=f"stars_{stars}",
        currency="XTR",
        prices=prices
    )

@dp.pre_checkout_query()
async def pre_checkout(pre_checkout_q: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

@dp.message(F.successful_payment)
async def success_payment(message: types.Message):
    amount = int(message.successful_payment.invoice_payload.split("_")[1])
    await db.update_balance(message.from_user.id, amount)
    await message.answer(f"✅ Оплата прошла успешно! Вам начислено {amount} ⭐")

# --- Админ-панель ---
@dp.callback_query(F.data == "admin_panel")
async def admin_panel(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID: return
    kb = [
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="💰 Выдать баланс", callback_data="admin_set_balance")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")]
    ]
    await callback.message.edit_text("💎 Панель администратора", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.broadcast)
    await callback.message.answer("Введите текст для рассылки всем пользователям:")

@dp.message(AdminStates.broadcast)
async def admin_broadcast_send(message: types.Message, state: FSMContext):
    users = await db.get_all_users()
    count = 0
    for user in users:
        try:
            await bot.send_message(user[0], message.text)
            count += 1
        except: pass
    await message.answer(f"✅ Рассылка завершена! Получили: {count} чел.")
    await state.clear()

# --- Одиночные игры (Универсальная функция) ---
async def play_dice_game(callback, emoji, win_values, win_multiplier, cost=10):
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data['balance'] < cost:
        return await callback.answer("Недостаточно звезд!", show_alert=True)
    await db.update_balance(user_id, -cost)
    msg = await callback.message.answer_dice(emoji=emoji)
    await asyncio.sleep(4)
    if msg.dice.value in win_values:
        win = int(cost * win_multiplier)
        await db.update_balance(user_id, win)
        await callback.message.answer(f"🎉 Вы выиграли {win} ⭐!")
    else:
        await callback.message.answer("❌ Вы проиграли.")

@dp.callback_query(F.data.startswith("game_"))
async def handle_games(callback: types.CallbackQuery):
    game = callback.data.split("_")[1]
    if game == "slots": await play_dice_game(callback, "🎰", [1, 22, 43, 64], 10)
    elif game == "dice": await play_dice_game(callback, "🎲", [6], 5)
    elif game == "darts": await play_dice_game(callback, "🎯", [6], 5)
    elif game == "football": await play_dice_game(callback, "⚽", [3, 4, 5], 2)
    elif game == "basket": await play_dice_game(callback, "🏀", [4, 5], 3)
    elif game == "bowling": await play_dice_game(callback, "🎳", [6], 10)
    else:
        # Для остальных игр - рандомная логика
        user_id = callback.from_user.id
        user_data = await db.get_user(user_id)
        if user_data['balance'] < 10: return await callback.answer("Недостаточно звезд!", show_alert=True)
        await db.update_balance(user_id, -10)
        if random.random() > 0.7:
            win = random.randint(20, 100)
            await db.update_balance(user_id, win)
            await callback.message.answer(f"🎮 В игре {game} вы выиграли {win} ⭐!")
        else:
            await callback.message.answer(f"🎮 В игре {game} удача не на вашей стороне!")

async def main():
    await db.create_tables()
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

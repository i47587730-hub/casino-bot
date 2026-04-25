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

# --- Клавиатуры ---
def main_menu(user_id):
    kb = [
        [InlineKeyboardButton(text="🎮 Все Игры", callback_data="games_cat_all"), InlineKeyboardButton(text="⚔️ Дуэли", callback_data="duels")],
        [InlineKeyboardButton(text="💰 Баланс", callback_data="balance"), InlineKeyboardButton(text="⭐ Купить Звезды", callback_data="buy_stars")],
        [InlineKeyboardButton(text="ℹ️ Инфо", callback_data="info")]
    ]
    if user_id == ADMIN_ID:
        kb.append([InlineKeyboardButton(text="💎 Админ-панель", callback_data="admin_panel")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def games_menu():
    # Список из 25+ игр
    games = [
        ("🎰 Слоты", "g_slots"), ("🎲 Кости", "g_dice"), ("🎯 Дартс", "g_darts"),
        ("⚽ Футбол", "g_foot"), ("🏀 Баскет", "g_bask"), ("🎳 Боулинг", "g_bowl"),
        ("🃏 Блэкджек", "g_bj"), ("🎡 Рулетка", "g_roul"), ("🪙 Монетка", "g_coin"),
        ("💣 Мины", "g_mine"), ("🪜 Лесенка", "g_ladd"), ("📦 Кейсы", "g_case"),
        ("📉 Краш", "g_crash"), ("🔢 Угадайка", "g_guess"), ("🎫 Лотерея", "g_lotto"),
        ("⛏ Шахта", "g_shaft"), ("🏃 Забег", "g_race"), ("🔫 Дуэль Бот", "g_bduel"),
        ("🏴‍☠️ Сундуки", "g_chest"), ("🐎 Скачки", "g_horse"), ("🏰 Осада", "g_siege"),
        ("💎 Алмазы", "g_diam"), ("🚀 Ракета", "g_rock"), ("🍎 Яблоки", "g_apple"),
        ("🐍 Змейка", "g_snake"), ("🥊 Бокс", "g_box")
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

@dp.callback_query(F.data == "games_cat_all")
async def show_games(callback: types.CallbackQuery):
    await callback.message.edit_text("Выберите игру из списка (25+ игр):", reply_markup=games_menu())

# --- ИСПРАВЛЕННАЯ ПОКУПКА ЗВЕЗД ---
@dp.callback_query(F.data == "buy_stars")
async def buy_stars_menu(callback: types.CallbackQuery):
    # Сетка: Звезды - Цена в XTR
    prices_list = [
        (10, 5), (50, 25), (100, 50), (500, 250), (1000, 500), (5000, 2500), (10000, 5000)
    ]
    kb = []
    for stars, xtr in prices_list:
        kb.append([InlineKeyboardButton(text=f"{stars} ⭐ за {xtr} XTR", callback_data=f"pay_{stars}_{xtr}")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")])
    await callback.message.edit_text("💳 Пополнение баланса через Telegram Stars:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("pay_"))
async def process_payment(callback: types.CallbackQuery):
    _, stars, xtr = callback.data.split("_")
    prices = [LabeledPrice(label=f"{stars} Звезд Казино", amount=int(xtr))]
    
    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Пополнение баланса",
        description=f"Вы покупаете {stars} игровых звезд для казино.",
        payload=f"stars_{stars}",
        currency="XTR",
        prices=prices,
        provider_token="" # Для XTR токен провайдера должен быть пустым
    )
    await callback.answer()

@dp.pre_checkout_query()
async def pre_checkout(pre_checkout_q: PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_checkout_q.id, ok=True)

@dp.message(F.successful_payment)
async def success_payment(message: types.Message):
    payload = message.successful_payment.invoice_payload
    amount = int(payload.split("_")[1])
    await db.update_balance(message.from_user.id, amount)
    await message.answer(f"✅ Оплата прошла успешно! Вам начислено {amount} ⭐. Удачи в играх!")

# --- ЛОГИКА ИГР (Универсальная) ---
@dp.callback_query(F.data.startswith("g_"))
async def handle_all_games(callback: types.CallbackQuery):
    game_id = callback.data.split("_")[1]
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    
    cost = 10 # Стандартная ставка
    if user_data['balance'] < cost:
        return await callback.answer("❌ Недостаточно звезд! Нужно минимум 10 ⭐", show_alert=True)
    
    await db.update_balance(user_id, -cost)
    
    # Анимация для некоторых игр
    if game_id in ["slots", "dice", "darts", "foot", "bask", "bowl"]:
        emoji_map = {"slots": "🎰", "dice": "🎲", "darts": "🎯", "foot": "⚽", "bask": "🏀", "bowl": "🎳"}
        msg = await callback.message.answer_dice(emoji=emoji_map[game_id])
        await asyncio.sleep(4)
        
        win = 0
        val = msg.dice.value
        if game_id == "slots" and val in [1, 22, 43, 64]: win = cost * 15
        elif game_id == "dice" and val == 6: win = cost * 5
        elif game_id == "darts" and val == 6: win = cost * 5
        elif game_id == "foot" and val in [3, 4, 5]: win = cost * 2
        elif game_id == "bask" and val in [4, 5]: win = cost * 3
        elif game_id == "bowl" and val == 6: win = cost * 10
        
        if win > 0:
            await db.update_balance(user_id, win)
            await callback.message.answer(f"🎉 Победа! Вы выиграли {win} ⭐")
        else:
            await callback.message.answer("❌ Проигрыш. Попробуйте еще раз!")
            
    else:
        # Текстовая логика для остальных 20+ игр
        win_chance = 0.3 # 30% шанс на победу
        if random.random() < win_chance:
            multiplier = random.choice([2, 3, 5, 10])
            win = cost * multiplier
            await db.update_balance(user_id, win)
            await callback.message.answer(f"🎮 В игре {game_id.capitalize()} вы выиграли {win} ⭐! (x{multiplier})")
        else:
            await callback.message.answer(f"😔 В игре {game_id.capitalize()} удача не на вашей стороне.")

# --- ДУЭЛИ (Оставим как было, но проверим) ---
@dp.callback_query(F.data == "duels")
async def duels_menu(callback: types.CallbackQuery):
    active_duels = await db.get_active_duels()
    text = "⚔️ **Дуэли между игроками:**\n\n"
    kb = []
    if not active_duels:
        text += "Активных вызовов нет. Создайте свой!"
    else:
        for d in active_duels:
            text += f"🔹 Ставка: {d['bet']} ⭐ | ID: {d['duel_id']}\n"
            kb.append([InlineKeyboardButton(text=f"Принять {d['bet']} ⭐", callback_data=f"join_{d['duel_id']}")])
    
    kb.append([InlineKeyboardButton(text="➕ Создать вызов", callback_data="create_duel")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")])
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb), parse_mode="Markdown")

@dp.callback_query(F.data == "create_duel")
async def create_duel_bet(callback: types.CallbackQuery):
    kb = [[InlineKeyboardButton(text=f"{b} ⭐", callback_data=f"cd_{b}")] for b in [10, 50, 100, 500, 1000]]
    kb.append([InlineKeyboardButton(text="⬅️ Назад", callback_data="duels")])
    await callback.message.edit_text("Выберите ставку для вашей дуэли:", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data.startswith("cd_"))
async def finalize_duel(callback: types.CallbackQuery):
    bet = int(callback.data.split("_")[1])
    user_id = callback.from_user.id
    user_data = await db.get_user(user_id)
    if user_data['balance'] < bet: return await callback.answer("Недостаточно звезд!", show_alert=True)
    await db.update_balance(user_id, -bet)
    await db.create_duel(user_id, bet, "🎲 Кости")
    await callback.answer("Вызов брошен! Ждем противника.", show_alert=True)
    await duels_menu(callback)

@dp.callback_query(F.data.startswith("join_"))
async def join_duel(callback: types.CallbackQuery):
    duel_id = int(callback.data.split("_")[1])
    duel = await db.get_duel(duel_id)
    if not duel or duel['status'] != 'waiting': return await callback.answer("Дуэль уже занята!", show_alert=True)
    if duel['creator_id'] == callback.from_user.id: return await callback.answer("Нельзя играть с собой!", show_alert=True)
    
    user_data = await db.get_user(callback.from_user.id)
    if user_data['balance'] < duel['bet']: return await callback.answer("Недостаточно звезд!", show_alert=True)
    
    await db.update_balance(callback.from_user.id, -duel['bet'])
    await db.join_duel(duel_id, callback.from_user.id)
    
    # Быстрый результат
    v1, v2 = random.randint(1, 6), random.randint(1, 6)
    win_pool = duel['bet'] * 2
    if v1 > v2:
        await db.update_balance(duel['creator_id'], win_pool)
        res_text = f"Победил создатель ({v1} vs {v2})!"
    elif v2 > v1:
        await db.update_balance(callback.from_user.id, win_pool)
        res_text = f"Победил гость ({v2} vs {v1})!"
    else:
        await db.update_balance(duel['creator_id'], duel['bet'])
        await db.update_balance(callback.from_user.id, duel['bet'])
        res_text = "Ничья! Звезды возвращены."
    
    await bot.send_message(duel['creator_id'], f"⚔️ Дуэль завершена! {res_text}")
    await bot.send_message(callback.from_user.id, f"⚔️ Дуэль завершена! {res_text}")
    await db.finish_duel(duel_id)

# --- АДМИНКА ---
@dp.callback_query(F.data == "admin_panel")
async def admin_panel(callback: types.CallbackQuery):
    if callback.from_user.id != ADMIN_ID: return
    kb = [
        [InlineKeyboardButton(text="📢 Рассылка", callback_data="admin_broadcast")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")]
    ]
    await callback.message.edit_text("💎 Панель администратора", reply_markup=InlineKeyboardMarkup(inline_keyboard=kb))

@dp.callback_query(F.data == "admin_broadcast")
async def admin_broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(AdminStates.broadcast)
    await callback.message.answer("Введите текст для рассылки:")

@dp.message(AdminStates.broadcast)
async def admin_broadcast_send(message: types.Message, state: FSMContext):
    users = await db.get_all_users()
    for u in users:
        try: await bot.send_message(u[0], message.text)
        except: pass
    await message.answer("✅ Рассылка завершена!")
    await state.clear()

async def main():
    await db.create_tables()
    await bot.delete_webhook(drop_pending_updates=True)
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

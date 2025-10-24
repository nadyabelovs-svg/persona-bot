from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import random
import json
import os
from datetime import datetime

# Токен от BotFather
TOKEN = "8451564486:AAFgHwbMxbIvFTELSjdBPtiLboUvfaK4CmM"

# ID администратора
ADMIN_ID = "899466414"

# Файл для хранения данных о пользователях
DATA_FILE = "user_data.json"

# Загружаем данные о пользователях из файла
def load_user_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

# Сохраняем данные о пользователях в файл
def save_user_data():
    with open(DATA_FILE, 'w') as f:
        json.dump(user_data, f)

# Загружаем данные при запуске
user_data = load_user_data()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Купить билет", callback_data="buy_ticket")],
        [InlineKeyboardButton("Попытать удачу", callback_data="try_luck")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Добро пожаловать! Выберите действие:", 
        reply_markup=reply_markup
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = str(query.from_user.id)
    username = query.from_user.username or query.from_user.first_name

    if query.data == "buy_ticket":
        keyboard = [
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🎪 *Сладость или гадость!*\n\n"
            "Для покупки билета\n"
            "Переведи 666 ₽ (в комментариях оставь свой телеграмм ник)\n"
            "по номеру 89107290971 (Яндекс банк)\n\n"
            "После оплаты пришли скриншот @nelbelka",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "try_luck":
        game_keyboard = [
            [InlineKeyboardButton("🎲 Кидать кость", callback_data="roll_dice")],
            [InlineKeyboardButton("💳 Хочу просто купить", callback_data="buy_in_game")],
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(game_keyboard)
        
        await query.edit_message_text(
            "🎰 *Мы просто хотели продать тебе билет на PERSONA.*\n"
            "Но ты оказался ещё азартнее, чем мы могли предположить\n\n"
            "*Правила просты*\n\n"
            "1. Кидаешь кубик. Один раз\n"
            "2. Выпадает шестёрка — билет твой. Бесплатно\n"
            "3. Любая другая цифра — платишь 1332 рубля\n\n"
            "Шансы 1 к 6.\n"
            "Идеально, чтобы проверить, действительно ли «удача на твоей стороне» или это просто красивая сказка.\n\n"
            "Готов рискнуть? Или будешь и дальше делать вид, что не хочешь выиграть билет просто так?\n\n"
            "P.S. Кубик уже в твоих руках. Сделай бросок)",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "roll_dice":
        if user_id in user_data and user_data[user_id].get("dice_rolled", False):
            if user_id not in user_data:
                user_data[user_id] = {}
            user_data[user_id]["username"] = username
            user_data[user_id]["cheat_attempts"] = user_data[user_id].get("cheat_attempts", 0) + 1
            user_data[user_id]["last_cheat_attempt"] = datetime.now().isoformat()
            save_user_data()
            
            keyboard = [
                [InlineKeyboardButton("😔 Ладно :с", callback_data="back_to_main")],
                [InlineKeyboardButton("💳 Купить билет", callback_data="buy_after_cheat")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "🎲 *А-та-та*\n"
                "*Жулик, не жульничай!*\n"
                "*Попытка была только одна!*",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )
            return
        
        dice_roll = random.randint(1, 64)
        win = (dice_roll == 1)
        shown_roll = 6 if win else random.randint(1, 5)
        
        if user_id not in user_data:
            user_data[user_id] = {}
        user_data[user_id]["dice_rolled"] = True
        user_data[user_id]["username"] = username
        user_data[user_id]["roll_time"] = datetime.now().isoformat()
        user_data[user_id]["actual_roll"] = dice_roll
        user_data[user_id]["shown_roll"] = shown_roll
        user_data[user_id]["win"] = win
        save_user_data()
        
        if win:
            keyboard = [
                [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                "🎲 *Выпало: 6*\n\n"
                "🎉 *Поздравляем, сегодня удача явно на вашей стороне!*\n\n"
                "Чтобы получить ваш подарочный билет, напишите кодовую фразу: \"Поводок\"\n\n"
                "Отправьте эту фразу в ответ на это сообщение нашему администратору @nelbelka",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )
        else:
            keyboard = [
                [InlineKeyboardButton("💳 Купить билет", callback_data="buy_after_loss")],
                [InlineKeyboardButton("⬅️ Назад", callback_data="try_luck")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(
                f"🎲 *Выпало: {shown_roll}*\n\n"
                "*А ты нам нравишься*\n"
                "*Мы ценим смелых*\n"
                "*Но увы, сегодня удача от тебя отвернулась*",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )

    elif query.data == "buy_after_cheat":
        keyboard = [
            [InlineKeyboardButton("⬅️ Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "💳 *Для покупки билета*\n\n"
            "Переведи 1332 ₽\n"
            "по номеру 89107290971 (Яндекс банк)\n"
            "(в комментариях оставь свой телеграмм ник)\n\n"
            "После оплаты пришли скриншот @nelbelka",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "buy_after_loss":
        keyboard = [
            [InlineKeyboardButton("⬅️ Назад", callback_data="try_luck")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "💳 *Для покупки билета*\n\n"
            "Переведи 1332 ₽\n"
            "по номеру 89107290971 (Яндекс банк)\n"
            "(в комментариях оставь свой телеграмм ник)\n\n"
            "После оплаты пришли скриншот @nelbelka",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "buy_in_game":
        keyboard = [
            [InlineKeyboardButton("⬅️ Назад", callback_data="try_luck")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "🎪 *Сладость или гадость!*\n\n"
            "Для покупки билета\n"
            "Переведи 666 ₽ (в комментариях оставь свой телеграмм ник)\n"
            "по номеру 89107290971 (Яндекс банк)\n\n"
            "После оплаты пришли скриншот @nelbelka",
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )

    elif query.data == "back_to_main":
        keyboard = [
            [InlineKeyboardButton("Купить билет", callback_data="buy_ticket")],
            [InlineKeyboardButton("Попытать удачу", callback_data="try_luck")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            "Добро пожаловать! Выберите действие:", 
            reply_markup=reply_markup
        )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    
    if user_id != ADMIN_ID:
        await update.message.reply_text("У вас нет прав для просмотра статистики.")
        return
    
    rolled_users = {uid: data for uid, data in user_data.items() if data.get("dice_rolled", False)}
    total_rolled = len(rolled_users)
    winners = {uid: data for uid, data in rolled_users.items() if data.get("win", False)}
    total_winners = len(winners)
    cheaters = {uid: data for uid, data in user_data.items() if data.get("cheat_attempts", 0) > 0}
    total_cheaters = len(cheaters)
    total_cheat_attempts = sum(data.get("cheat_attempts", 0) for data in cheaters.values())
    
    message = f"📊 *Статистика пользователей:*\n\n"
    message += f"Всего кинули кость: {total_rolled}\n"
    message += f"Выиграли: {total_winners}\n"
    message += f"Попыток жульничества: {total_cheat_attempts} от {total_cheaters} пользователей\n\n"
    
    if total_rolled > 0:
        message += "*Детальная статистика бросков:*\n"
        for i, (uid, data) in enumerate(rolled_users.items(), 1):
            username = data.get("username", "Неизвестно")
            roll_time = data.get("roll_time", "Неизвестно")
            shown_roll = data.get("shown_roll", "?")
            actual_roll = data.get("actual_roll", "?")
            win = data.get("win", False)
            
            try:
                dt = datetime.fromisoformat(roll_time)
                formatted_time = dt.strftime("%d.%m.%Y %H:%M:%S")
            except:
                formatted_time = roll_time
            
            result = "🎉 ВЫИГРЫШ" if win else "💸 ПРОИГРЫШ"
            message += f"{i}. @{username}\n"
            message += f"   Время: {formatted_time}\n"
            message += f"   Результат: {result}\n"
            message += f"   Показано: {shown_roll}, Реальное: {actual_roll}/64\n\n"
    
    if total_cheaters > 0:
        message += "*Попытки жульничества:*\n"
        for i, (uid, data) in enumerate(cheaters.items(), 1):
            username = data.get("username", "Неизвестно")
            attempts = data.get("cheat_attempts", 0)
            last_attempt = data.get("last_cheat_attempt", "Неизвестно")
            
            try:
                dt = datetime.fromisoformat(last_attempt)
                formatted_time = dt.strftime("%d.%m.%Y %H:%M:%S")
            except:
                formatted_time = last_attempt
                
            message += f"{i}. @{username} - {attempts} попыток, последняя: {formatted_time}\n"
    
    await update.message.reply_text(message, parse_mode="Markdown")

def main():
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    print("🎭 Бот PERSONA запущен! Нажмите Ctrl+C для остановки")
    application.run_polling()

if __name__ == "__main__":
    main()

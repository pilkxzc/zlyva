import asyncio
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from database import Database
from scheduler import PostScheduler
from config import BOT_TOKEN, ADMIN_ID

# Налаштування логування
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self):
        self.db = Database()
        self.scheduler = PostScheduler()
        self.user_states = {}  # Зберігання станів користувачів
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка команди /start"""
        user = update.effective_user
        self.db.add_user(user.id, user.username, user.first_name, user.last_name)
        
        welcome_text = f"""
👋 Вітаю, {user.first_name}!

Я бот підтримки для нашого телеграм каналу. Ось що я можу:

📝 **Пропозиція поста** - запропонувати свій пост для каналу
🆘 **Підтримка** - зв'язатися з адміністрацією
📢 **Розсилка** - отримувати важливі повідомлення

Оберіть потрібну опцію:
        """
        
        keyboard = [
            [InlineKeyboardButton("📝 Запропонувати пост", callback_data="propose_post")],
            [InlineKeyboardButton("🆘 Підтримка", callback_data="support")],
            [InlineKeyboardButton("ℹ️ Інформація", callback_data="info")]
        ]
        
        if str(user.id) == ADMIN_ID:
            keyboard.append([InlineKeyboardButton("🔧 Адмін панель", callback_data="admin_panel")])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text(welcome_text, reply_markup=reply_markup)
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка натискань кнопок"""
        query = update.callback_query
        await query.answer()
        
        if query.data == "propose_post":
            await self.start_post_proposal(query, context)
        elif query.data == "support":
            await self.start_support(query, context)
        elif query.data == "info":
            await self.show_info(query, context)
        elif query.data == "admin_panel":
            await self.show_admin_panel(query, context)
        elif query.data == "back_to_main":
            await self.back_to_main_menu(query, context)
        elif query.data.startswith("admin_"):
            await self.handle_admin_actions(query, context)
    
    async def start_post_proposal(self, query, context):
        """Початок процесу пропозиції поста"""
        self.user_states[query.from_user.id] = "waiting_for_post_content"
        
        text = """
📝 **Пропозиція поста**

Надішліть текст вашого поста. Ви можете додати:
• Текст повідомлення
• Фото, відео або документи

Для скасування надішліть /cancel
        """
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def start_support(self, query, context):
        """Початок звернення підтримки"""
        self.user_states[query.from_user.id] = "waiting_for_support_message"
        
        text = """
🆘 **Підтримка**

Опишіть ваше питання або проблему, і ми зв'яжемося з вами найближчим часом.

Для скасування надішліть /cancel
        """
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_info(self, query, context):
        """Показ інформації про бота"""
        text = """
ℹ️ **Інформація про бота**

Цей бот створений для:
• Прийому пропозицій постів від підписників
• Надання підтримки користувачам
• Розсилки важливих повідомлень

Для зв'язку з адміністрацією використовуйте кнопку "Підтримка"
        """
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_admin_panel(self, query, context):
        """Показ адмін панелі"""
        if str(query.from_user.id) != ADMIN_ID:
            await query.edit_message_text("❌ У вас немає доступу до адмін панелі")
            return
        
        text = """
🔧 **Адмін панель**

Оберіть дію:
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Пропозиції постів", callback_data="admin_proposals")],
            [InlineKeyboardButton("🆘 Звернення підтримки", callback_data="admin_support")],
            [InlineKeyboardButton("📅 Заплановані пости", callback_data="admin_scheduled")],
            [InlineKeyboardButton("📢 Розсилка", callback_data="admin_broadcast")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def handle_admin_actions(self, query, context):
        """Обробка адмін дій"""
        if str(query.from_user.id) != ADMIN_ID:
            return
        
        if query.data == "admin_proposals":
            await self.show_proposals(query, context)
        elif query.data == "admin_support":
            await self.show_support_tickets(query, context)
        elif query.data == "admin_scheduled":
            await self.show_scheduled_posts(query, context)
        elif query.data == "admin_broadcast":
            await self.start_broadcast(query, context)
    
    async def show_proposals(self, query, context):
        """Показ пропозицій постів"""
        proposals = self.db.get_post_proposals('pending')
        
        if not proposals:
            text = "📊 Немає нових пропозицій постів"
        else:
            text = f"📊 **Пропозиції постів** ({len(proposals)})\n\n"
            for i, proposal in enumerate(proposals[:5], 1):  # Показуємо перші 5
                proposal_id, user_id, username, content, media_files, status, admin_comment, created_at = proposal
                text += f"{i}. Від: @{username or 'Невідомий'}\n"
                text += f"   Текст: {content[:50]}...\n"
                text += f"   Дата: {created_at}\n\n"
        
        keyboard = [
            [InlineKeyboardButton("✅ Прийняти", callback_data="admin_accept_proposal")],
            [InlineKeyboardButton("❌ Відхилити", callback_data="admin_reject_proposal")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_support_tickets(self, query, context):
        """Показ звернень підтримки"""
        tickets = self.db.get_support_tickets('open')
        
        if not tickets:
            text = "🆘 Немає відкритих звернень підтримки"
        else:
            text = f"🆘 **Звернення підтримки** ({len(tickets)})\n\n"
            for i, ticket in enumerate(tickets[:5], 1):
                ticket_id, user_id, username, message, status, admin_response, created_at = ticket
                text += f"{i}. Від: @{username or 'Невідомий'}\n"
                text += f"   Повідомлення: {message[:50]}...\n"
                text += f"   Дата: {created_at}\n\n"
        
        keyboard = [
            [InlineKeyboardButton("💬 Відповісти", callback_data="admin_reply_ticket")],
            [InlineKeyboardButton("✅ Закрити", callback_data="admin_close_ticket")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def show_scheduled_posts(self, query, context):
        """Показ запланованих постів"""
        posts = self.db.get_scheduled_posts('pending')
        
        if not posts:
            text = "📅 Немає запланованих постів"
        else:
            text = f"📅 **Заплановані пости** ({len(posts)})\n\n"
            for i, post in enumerate(posts[:5], 1):
                post_id, content, media_files, scheduled_time, status, created_at = post
                text += f"{i}. Текст: {content[:50]}...\n"
                text += f"   Час: {scheduled_time}\n\n"
        
        keyboard = [
            [InlineKeyboardButton("➕ Додати пост", callback_data="admin_add_post")],
            [InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def start_broadcast(self, query, context):
        """Початок розсилки"""
        self.user_states[query.from_user.id] = "waiting_for_broadcast_message"
        
        text = """
📢 **Розсилка повідомлення**

Надішліть текст повідомлення для розсилки всім підписникам.

Для скасування надішліть /cancel
        """
        
        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="admin_panel")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(text, reply_markup=reply_markup)
    
    async def back_to_main_menu(self, query, context):
        """Повернення до головного меню"""
        await self.start(Update(0), context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка текстових повідомлень"""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        if message_text == "/cancel":
            self.user_states.pop(user_id, None)
            await update.message.reply_text("❌ Дію скасовано")
            await self.start(update, context)
            return
        
        user_state = self.user_states.get(user_id)
        
        if user_state == "waiting_for_post_content":
            await self.handle_post_proposal(update, context)
        elif user_state == "waiting_for_support_message":
            await self.handle_support_message(update, context)
        elif user_state == "waiting_for_broadcast_message":
            await self.handle_broadcast_message(update, context)
        else:
            await update.message.reply_text("Використовуйте /start для початку роботи з ботом")
    
    async def handle_post_proposal(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка пропозиції поста"""
        user = update.effective_user
        content = update.message.text
        
        # Збереження пропозиції
        proposal_id = self.db.add_post_proposal(user.id, user.username, content)
        
        # Повідомлення адміну
        if ADMIN_ID:
            admin_message = f"""
📝 **Нова пропозиція поста**

Від: @{user.username or 'Невідомий'} (ID: {user.id})
Текст: {content}

ID пропозиції: {proposal_id}
            """
            await context.bot.send_message(chat_id=ADMIN_ID, text=admin_message)
        
        # Підтвердження користувачу
        await update.message.reply_text("✅ Ваша пропозиція успішно надіслана! Ми розглянемо її найближчим часом.")
        
        self.user_states.pop(user.id, None)
        await self.start(update, context)
    
    async def handle_support_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка звернення підтримки"""
        user = update.effective_user
        message = update.message.text
        
        # Збереження звернення
        ticket_id = self.db.add_support_ticket(user.id, user.username, message)
        
        # Повідомлення адміну
        if ADMIN_ID:
            admin_message = f"""
🆘 **Нове звернення підтримки**

Від: @{user.username or 'Невідомий'} (ID: {user.id})
Повідомлення: {message}

ID звернення: {ticket_id}
            """
            await context.bot.send_message(chat_id=ADMIN_ID, text=admin_message)
        
        # Підтвердження користувачу
        await update.message.reply_text("✅ Ваше звернення успішно надіслане! Ми зв'яжемося з вами найближчим часом.")
        
        self.user_states.pop(user.id, None)
        await self.start(update, context)
    
    async def handle_broadcast_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обробка повідомлення для розсилки"""
        if str(update.effective_user.id) != ADMIN_ID:
            return
        
        message = update.message.text
        
        # Розсилка повідомлення
        await self.scheduler.send_broadcast(message)
        
        await update.message.reply_text("✅ Розсилка успішно виконана!")
        
        self.user_states.pop(update.effective_user.id, None)
        await self.start(update, context)
    
    def run(self):
        """Запуск бота"""
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Додавання обробників
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CallbackQueryHandler(self.button_handler))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Запуск планувальника в окремому потоці
        import threading
        scheduler_thread = threading.Thread(target=self.scheduler.start_scheduler)
        scheduler_thread.daemon = True
        scheduler_thread.start()
        
        # Запуск бота
        application.run_polling()

if __name__ == "__main__":
    bot = TelegramBot()
    bot.run() 
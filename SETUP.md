# Детальні інструкції налаштування бота

## Крок 1: Створення бота в Telegram

1. **Знайдіть @BotFather** в Telegram
2. **Відправте команду** `/newbot`
3. **Введіть назву бота** (наприклад: "Мій канал бот")
4. **Введіть username бота** (наприклад: "my_channel_bot")
5. **Скопіюйте токен** - він виглядає як `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`

## Крок 2: Отримання ID каналу

### Для публічного каналу:
- Використовуйте @username каналу (наприклад: `@my_channel`)

### Для приватного каналу:
1. Додайте бота в канал як адміністратора
2. Надішліть повідомлення в канал
3. Перейдіть за посиланням: `https://api.telegram.org/bot<BOT_TOKEN>/getUpdates`
4. Знайдіть `"chat":{"id":-1001234567890}` - це ID каналу

## Крок 3: Отримання вашого Telegram ID

1. **Знайдіть @userinfobot** в Telegram
2. **Відправте будь-яке повідомлення**
3. **Скопіюйте ваш ID** (наприклад: `123456789`)

## Крок 4: Налаштування файлів

### Створення .env файлу:
```bash
# Скопіюйте env_example.txt в .env
cp env_example.txt .env
```

### Редагування .env файлу:
```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
CHANNEL_ID=@my_channel
ADMIN_ID=123456789
```

## Крок 5: Встановлення залежностей

```bash
# Встановлення Python залежностей
pip install -r requirements.txt
```

## Крок 6: Тестування бота

```bash
# Запуск тестів
python test_bot.py
```

## Крок 7: Запуск бота

```bash
# Запуск основного бота
python bot.py
```

## Налаштування прав бота в каналі

### Необхідні права:
- ✅ **Надсилання повідомлень**
- ✅ **Редагування повідомлень**
- ✅ **Видалення повідомлень**
- ✅ **Додавання адміністраторів**

### Як надати права:
1. Відкрийте канал
2. Натисніть на назву каналу
3. Оберіть "Адміністратори"
4. Додайте бота
5. Надайте необхідні права

## Розширені налаштування

### Автоматичний запуск (Linux/Mac):
```bash
# Створення systemd сервісу
sudo nano /etc/systemd/system/telegram-bot.service
```

```ini
[Unit]
Description=Telegram Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Запуск сервісу
sudo systemctl enable telegram-bot
sudo systemctl start telegram-bot
```

### Автоматичний запуск (Windows):
1. Створіть .bat файл:
```batch
@echo off
cd /d "C:\path\to\bot"
python bot.py
pause
```

2. Додайте в автозавантаження через Task Scheduler

## Моніторинг та логування

### Перегляд логів:
```bash
# Логи бота
tail -f bot.log

# Логи системи (Linux)
sudo journalctl -u telegram-bot -f
```

### Створення лог файлу:
Додайте в `bot.py`:
```python
import logging
logging.basicConfig(
    filename='bot.log',
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
```

## Резервне копіювання

### Автоматичне резервне копіювання:
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d_%H%M%S)
cp bot_database.db backup_$DATE.db
```

### Cron job для автоматичного резервного копіювання:
```bash
# Додати в crontab
0 2 * * * /path/to/backup.sh
```

## Безпека

### Рекомендації:
1. **Не публікуйте токен бота**
2. **Використовуйте .env файл**
3. **Регулярно оновлюйте залежності**
4. **Моніторте логи на підозрілу активність**
5. **Робіть резервні копії бази даних**

### Обмеження доступу:
```python
# В config.py додайте список дозволених користувачів
ALLOWED_USERS = [123456789, 987654321]
```

## Вирішення проблем

### Помилка "Unauthorized":
- Перевірте правильність токена бота
- Переконайтеся, що бот не заблокований

### Помилка "Chat not found":
- Перевірте ID каналу
- Переконайтеся, що бот доданий в канал

### Помилка "Forbidden":
- Перевірте права бота в каналі
- Переконайтеся, що бот є адміністратором

### Бот не відповідає:
- Перевірте логи на помилки
- Переконайтеся, що бот запущений
- Перевірте інтернет з'єднання

## Підтримка

При виникненні проблем:
1. Перевірте логи бота
2. Переконайтеся в правильності налаштувань
3. Запустіть тести: `python test_bot.py`
4. Перевірте документацію в README.md 
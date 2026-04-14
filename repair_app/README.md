# Приложение для выбора ремонтных компаний

Django-приложение с тремя ролями пользователей: **Клиент**, **Компания**, **Владелец приложения**.

## Возможности

### Для клиента:
- Простая регистрация и вход
- Просмотр карточек компаний с рейтингами
- Выбор компании и создание заказа в 2 клика
- Чат с исполнителем
- Подписание договора
- Оценка выполненной работы

### Для компании:
- Создание профиля компании
- Добавление услуг
- Управление заказами
- Чат с клиентами
- Подписание договоров
- Изменение статуса заказов

### Для владельца приложения:
- Полная отчетность по всем заказам
- Просмотр всей коммуникации между клиентами и исполнителями
- Статусы подписания договоров
- Статистика по пользователям и заказам
- Управление через Django Admin

## Установка

### 1. Требования
- Python 3.10+
- PostgreSQL 12+
- pip

### 2. Установка зависимостей
```bash
cd repair_app
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install django psycopg2-binary python-dotenv pillow
```

### 3. Настройка PostgreSQL
```sql
CREATE DATABASE repair_db;
CREATE USER postgres WITH PASSWORD 'postgres';
GRANT ALL PRIVILEGES ON DATABASE repair_db TO postgres;
```

### 4. Настройка .env
Создайте файл `.env` в корне проекта:
```env
DB_NAME=repair_db
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=your-secret-key-change-in-production
DEBUG=True
```

### 5. Миграции
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Создание суперпользователя (владелец)
```bash
python manage.py createsuperuser
# Введите данные, затем в админке установите роль "owner"
```

### 7. Запуск
```bash
python manage.py runserver
```

Приложение доступно по адресу: http://127.0.0.1:8000/
Админка: http://127.0.0.1:8000/admin/

## Структура проекта

```
repair_app/
├── config/                 # Настройки Django
│   ├── settings.py        # Конфигурация
│   ├── urls.py            # URL-маршруты
│   └── wsgi.py
├── core/                   # Основное приложение
│   ├── models.py          # Модели данных
│   ├── views.py           # Представления
│   ├── forms.py           # Формы
│   ├── admin.py           # Админ-панель
│   └── templates/core/    # HTML-шаблоны
├── manage.py
└── .env                   # Переменные окружения
```

## Модели данных

- **User** - Пользователь (клиент, компания, владелец)
- **Company** - Компания по ремонту
- **Service** - Услуги компании
- **Order** - Заказ клиента
- **Message** - Сообщения в чате
- **Review** - Отзывы и рейтинги

## Роли пользователей

При регистрации выберите роль:
- `client` - Клиент (по умолчанию)
- `company` - Компания (исполнитель)
- `owner` - Владелец приложения (администратор)

## Лицензия

MIT

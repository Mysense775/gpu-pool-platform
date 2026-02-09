# GPU Pool Platform

Платформа для агрегации GPU-мощностей с системой аренды и пассивного дохода.

## 🚀 Быстрый старт

### Требования
- Docker + Docker Compose
- Git

### Запуск

```bash
# Клонировать репозиторий
git clone https://github.com/Mysense775/gpu-pool-platform.git
cd gpu-pool-platform

# Запустить все сервисы
cd docker
docker-compose up -d

# Применить миграции (первый запуск)
docker-compose exec backend alembic upgrade head
```

### Доступ
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📁 Структура проекта

```
gpu-pool-platform/
├── backend/           # FastAPI backend
│   ├── main.py       # Основное приложение
│   ├── models.py     # SQLAlchemy модели
│   ├── schemas.py    # Pydantic схемы
│   ├── auth.py       # Авторизация JWT
│   └── requirements.txt
├── frontend/         # React frontend
│   ├── src/
│   │   ├── App.js   # Основной компонент
│   │   └── index.css # Стили
│   └── package.json
└── docker/          # Docker конфигурация
    └── docker-compose.yml
```

## ✅ Phase 1 MVP — Готово

- [x] Регистрация/авторизация по email
- [x] JWT токены с refresh
- [x] Защита от brute force
- [x] Управление GPU серверами (CRUD)
- [x] Базовый дашборд
- [x] Современный UI (Cyber-Green дизайн)

## 🔧 Технологический стек

**Backend:**
- FastAPI (Python)
- PostgreSQL
- SQLAlchemy + Alembic
- JWT авторизация
- bcrypt для паролей

**Frontend:**
- React 18
- React Router
- Axios
- CSS Grid/Flexbox

**Infrastructure:**
- Docker
- Docker Compose
- Redis (кеш)

## 📖 API Endpoints

### Authentication
- `POST /auth/register` — Регистрация
- `POST /auth/login` — Вход
- `POST /auth/refresh` — Обновление токена
- `POST /auth/logout` — Выход

### GPU Servers
- `GET /gpu-servers` — Список серверов
- `POST /gpu-servers` — Создать сервер
- `GET /gpu-servers/{id}` — Детали сервера
- `PUT /gpu-servers/{id}` — Обновить
- `DELETE /gpu-servers/{id}` — Удалить

### User
- `GET /users/me` — Профиль
- `GET /users/me/stats` — Статистика

## 🎨 Дизайн

Стиль: **Cyber-Green**
- Тёмная тема (#0a0f0a)
- Неоновый зелёный акцент (#00ff88)
- Современная типографика (Inter + JetBrains Mono)
- Адаптивный layout

## 📝 Лицензия

MIT

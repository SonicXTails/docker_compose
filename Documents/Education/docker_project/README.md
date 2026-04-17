# 🐳 MPT Docker Project

Учебный проект: Docker + Docker Compose с 4 сервисами.

## Архитектура

```
┌─────────────────────────────────────────────────────┐
│                   Docker Compose                    │
│                                                     │
│  ┌──────────┐   ┌──────────┐   ┌────────────────┐  │
│  │  nginx   │──▶│   api    │──▶│      db        │  │
│  │ :80      │   │ :8000    │   │  PostgreSQL:   │  │
│  │ (сайт)   │   │ (FastAPI)│   │  5432          │  │
│  └──────────┘   └──────────┘   └────────────────┘  │
│                                        ▲            │
│                     ┌──────────────────┘            │
│                     │  adminer :8080                │
│                     └───────────────────────────────┘
└─────────────────────────────────────────────────────┘
```

| Сервис   | Образ             | Порт | Назначение                    |
|----------|-------------------|------|-------------------------------|
| nginx    | nginx:alpine      | 80   | Статический сайт + прокси API |
| api      | (собственный)     | 8000 | FastAPI: калькулятор + RPS    |
| db       | postgres:16-alpine| 5432 | База данных PostgreSQL        |
| adminer  | adminer:latest    | 8080 | Веб-интерфейс к БД            |

## Требования

- Docker Desktop (Windows/Mac) или Docker Engine (Linux)
- Docker Compose v2+

Проверить установку:
```bash
docker --version
docker compose version
```

## Запуск

```bash
# 1. Распаковать архив и перейти в папку
cd docker_project

# 2. Собрать и запустить все контейнеры
docker compose up --build -d

# 3. Посмотреть статус
docker compose ps
```

## Проверка работы

### Сайт
Открой в браузере: **http://localhost**

На главной странице будут работать:
- 🧮 Калькулятор — вводишь числа, жмёшь «Вычислить», результат сохраняется в БД
- ✂️ Камень Ножницы Бумага — выбираешь ход, играешь против компьютера
- 📋 История — кнопки загружают последние записи из PostgreSQL

### API напрямую
Swagger UI с документацией: **http://localhost:8000/docs**

Примеры запросов через curl:
```bash
# Калькулятор: 10 + 5
curl -X POST http://localhost:8000/calc \
  -H "Content-Type: application/json" \
  -d '{"operation":"add","num1":10,"num2":5}'

# Деление: 20 / 4
curl -X POST http://localhost:8000/calc \
  -H "Content-Type: application/json" \
  -d '{"operation":"div","num1":20,"num2":4}'

# Игра (rock/paper/scissors)
curl -X POST http://localhost:8000/rps \
  -H "Content-Type: application/json" \
  -d '{"choice":"rock"}'

# История вычислений
curl http://localhost:8000/calc/history

# История игр
curl http://localhost:8000/rps/history
```

### Adminer (управление БД)
Открой: **http://localhost:8080**

Данные для входа:
- Система: **PostgreSQL**
- Сервер: **db**
- Пользователь: **postgres**
- Пароль: **postgres**
- База данных: **appdb**

Здесь можно смотреть таблицы `calc_history` и `rps_history`.

## Остановка

```bash
# Остановить контейнеры (данные сохраняются)
docker compose stop

# Остановить и удалить контейнеры
docker compose down

# Полная очистка включая данные БД
docker compose down -v
```

## Полезные команды

```bash
# Логи всех сервисов
docker compose logs

# Логи конкретного сервиса
docker compose logs api
docker compose logs db

# Зайти внутрь контейнера
docker compose exec api bash
docker compose exec db psql -U postgres -d appdb

# Посмотреть образы
docker images

# Посмотреть все контейнеры
docker ps -a
```

## Структура проекта

```
docker_project/
├── docker-compose.yml      # Оркестрация всех сервисов
├── api/
│   ├── Dockerfile          # Сборка Python-образа
│   ├── main.py             # FastAPI приложение
│   └── requirements.txt    # Python зависимости
├── nginx/
│   └── nginx.conf          # Конфигурация веб-сервера
└── site/
    ├── index.html           # Главная страница (с UI для API)
    ├── about.html
    ├── contact.html
    └── frog.html
```

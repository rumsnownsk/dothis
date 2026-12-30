# DoThis — приложение для управления привычками

## О проекте

DoThis — веб-приложение для управления привычками.

**Стек:** Django, PostgreSQL, Redis, Celery, nginx. Всё разворачивается в Docker.

## Требования

- [Docker](https://docs.docker.com/get-docker/) и Docker Compose
- Git

## Локальный запуск

> Этот же сценарий подходит для развёртывания на удалённом сервере (VPS).

### 1. Клонируйте репозиторий

```bash
git clone git@github.com:rumsnownsk/dothis.git && cd dothis
```

Имя папки создастся автоматически (`dothis`) — не меняйте его.

### 2. Создайте файл `.env`

Скопируйте шаблон и заполните значения:

```bash
cp .env.template .env
```

### 3. Поднимите контейнеры

```bash
docker compose up -d
```

### 4. Первый запуск: миграции и данные

Если запускаете проект впервые, выполните миграции и соберите статику:

```bash
docker compose run --rm web python manage.py migrate --noinput
docker compose run --rm web python manage.py collectstatic --noinput
```

По желанию можно загрузить дамп базы `dothis.sql` (файл приложен к сдаче домашки):

```bash
docker compose exec -T db psql -U <ваш_юзер> -d dothis < dothis.sql
```

а ещё! можно создать суперпользователя для входа в админку:

```bash
docker compose run --rm web python manage.py createsuperuser
```

### 5. Откройте сайт

- **Локально:** http://localhost:8080/api/admin/
- **На удалённом сервере (VPS):** http://`<ваш_IP>`:8080/api/admin/

> **Важно:** при развёртывании на VPS укажите `<ваш_IP>` в файле `.env`
> в переменных `CORS_ALLOWED_ORIGINS` и `CSRF_TRUSTED_ORIGINS`
> (пример смотрите в `.env.template`).

## Полезные команды

| Команда | Что делает |
|---|---|
| `docker compose up -d` | поднять контейнеры |
| `docker compose down` | остановить контейнеры |
| `docker compose down -v` | остановить контейнеры **и удалить тома** (данные базы будут потеряны) |
| `docker compose logs -f web` | смотреть логи сервиса |
| `docker volume prune` | удалить неиспользуемые тома |
## Деплой на сервер через CI/CD (опционально)

Проект деплоится автоматически через GitHub Actions: после мержа PR в `main`
пайплайн собирает образы, публикует их на Docker Hub и разворачивает стек
на сервере (pull → миграции → статика → запуск). Ручное копирование файлов
на сервер не требуется.

Чтобы воспроизвести деплой в собственном окружении:

1. Залейте код в свой репозиторий на GitHub.

2. Настройте секреты: Settings → Secrets and variables → Actions → New repository secret.

   | Секрет | Что класть |
   |---|---|
   | `SERVER_IP` | IP вашего VPS |
   | `SSH_USER` | имя пользователя на VPS |
   | `SSH_CONNECT_TO_VPS` | приватный SSH-ключ |
   | `DOCKER_HUB_USERNAME` | логин Docker Hub |
   | `DOCKER_HUB_ACCESS_TOKEN` | Personal Access Token Docker Hub |
   | `SECRET_KEY` | секретный ключ Django |

3. Склонируйте репозиторий на VPS в папку `~/dothis` — пайплайн рассчитывает
   именно на этот путь (на сервере должен быть установлен Git):

   ```bash
   git clone https://github.com/<ваш-логин>/dothis.git ~/dothis
   ```

4. Создайте в этой папке `.env` из шаблона `.env.example` и заполните значения.

5. После мержа PR в `main` пайплайн выполнит деплой автоматически.

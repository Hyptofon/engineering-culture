# Виробничий образ сервісу заявок кафедри (Helpdesk).

FROM python:3.12-slim

WORKDIR /app

# 1. Конфігурація приходить зі змінних оточення (без .env в образі).
# Вимикаємо .pyc і буферизацію виводу для миттєвих логів; задаємо шлях до пакета
# та інтерфейс 0.0.0.0, щоб сервіс слухав запити ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# 2. Залежності ставимо окремим шаром до копіювання коду, щоб редагування
# файлів у src/ не інвалідувало кеш pip install.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# 3. Принцип найменших привілеїв: процес не працює від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# 4. Оголошуємо порт і запускаємо через exec-form CMD (як у `make run`),
# щоб процес Python отримував SIGTERM напряму, а порт/хост йшли з оточення.
EXPOSE 8000
CMD ["python", "-m", "app"]

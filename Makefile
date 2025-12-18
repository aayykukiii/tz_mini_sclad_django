# Активировать виртуальное окружение (только для справки)
activate:
	.\venv\Scripts\activate

# Установка зависимостей
install:
	pip install -r requirements.txt

# Сборка зависимостей
freeze:
	pip freeze > requirements.txt

# Запуск сервера
run:
	python manage.py runserver

# Создать миграции
makemigrations:
	python manage.py makemigrations

# Применить миграции
migrate:
	python manage.py migrate

# Создать суперпользователя
superuser:
	python manage.py createsuperuser

# Полная инициализация проекта
init:
	pip install -r requirements.txt
	python manage.py makemigrations
	python manage.py migrate
	python manage.py runserver

# Очистка pycache
clean:
	find . -type d -name __pycache__ -exec rm -r {} +

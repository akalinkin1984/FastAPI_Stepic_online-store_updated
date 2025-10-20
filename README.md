Пример файла .env:  
PG_NAME=*******  
PG_USER=*******  
PG_PASSWORD=*******  
PG_HOST=*******  
PG_PORT=*******  
SECRET_KEY=*******
   
alembic revision --autogenerate -m "Create categories and products tables" - создание первой миграции  
alembic upgrade head - применение миграции  
  
uvicorn app.main:app --reload --port 8000 - запустить сервер
1, Tạo môi trường ảo 
python -m venv venv
venv\Scripts\activate
2, Cài thư viện
pip install -r requirements.txt
3, Chuyển DB về sqllite
Trong file settings.py, tìm phần này:
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'travelchatbot',
        'USER': 'postgres',
        'PASSWORD': '123456',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
Sau đó thay phần trên bằng 
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
4, Khởi động lại DB
python manage.py migrate
5, Chạy django
python manage.py runserver

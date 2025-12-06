

from pathlib import Path
from dotenv import load_dotenv
import environ
from urllib.parse import urlparse
import os

# Thiết lập biến môi trường 
env = environ.Env()
environ.Env.read_env()
# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")
# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-_5wi!a_snnj2x&a2)l9bt_25tbd((&@(la&mjkk)h1zle-s4)v'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

CLOUDRUN_SERVICE_URL = env("CLOUDRUN_SERVICE_URL", default=None)

if CLOUDRUN_SERVICE_URL:
    # Ví dụ CLOUDRUN_SERVICE_URL = "https://chatbot-xxxxxx.asia-southeast1.run.app"
    # -> netloc = "chatbot-xxxxxx.asia-southeast1.run.app"
    ALLOWED_HOSTS = [urlparse(CLOUDRUN_SERVICE_URL).netloc]
    CSRF_TRUSTED_ORIGINS = [CLOUDRUN_SERVICE_URL]
    SECURE_SSL_REDIRECT = True
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
else:
    # Local dev: cho phép tất cả host cho đỡ lỗi
    ALLOWED_HOSTS = ["*"]



# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'core',
    'django_crontab'
]
CRONJOBS = [
    # Chạy 23:55 mỗi ngày (múi giờ server). Nếu server UTC, cân nhắc lệch +7
    ("55 23 * * *", "django.core.management.call_command", ["export_consultations_eod"]),
    ("55 23 * * *", "django.core.management.call_command", ["build_small_exports"]),
    ("55 23 * * *", "django.core.management.call_command", ["build_tourist_chunked"]),
]
CRON_SECRET = os.environ.get("CRON_SECRET", "")

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'travelcrm.urls'
CSRF_TRUSTED_ORIGINS = [
    "https://chatbot-v3-1025937500188.asia-southeast1.run.app",
]



TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / "core" / "templates"],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'travelcrm.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

# ===== PostgreSQL =====
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.postgresql",
#         "NAME": os.getenv("PG_NAME"),
#         "USER": os.getenv("PG_USER"),
#         "PASSWORD": os.getenv("PG_PASSWORD"),
#         "HOST": os.getenv("PG_HOST"),
#         "PORT": os.getenv("PG_PORT"),
#     }
# }
# Cloud SQL Info
DB_NAME = "cap2_travelcrm" 
DB_USER = "travelcrm-db"
DB_PASSWORD = "Xoai12345?"
INSTANCE_CONNECTION_NAME = "instant-shard-479003-h4:asia-southeast1:travelcrm-db"

# Kiểm tra đang chạy trên Cloud Run hay Local
if os.environ.get("K_REVISION"):
    # === Chạy trên Cloud Run → dùng Unix socket ===
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": DB_NAME,
            "USER": DB_USER,
            "PASSWORD": DB_PASSWORD,
            "HOST": f"/cloudsql/{INSTANCE_CONNECTION_NAME}",
            "PORT": "",        # Socket → không cần PORT
        }
    }
else:
    # === Chạy LOCAL → dùng cloud-sql-proxy 127.0.0.1:5433 ===
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": DB_NAME,
            "USER": DB_USER,
            "PASSWORD": DB_PASSWORD,
            "HOST": "127.0.0.1",
            "PORT": "5433",
        }
    }

TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_TZ = True

# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "/static/"

STATICFILES_DIRS = [ BASE_DIR / "static" ] 

# Nơi collect static khi deploy (Whitenoise sẽ serve thư mục này)
STATIC_ROOT = BASE_DIR / "staticfiles"

# Whitenoise storage (nén + version hoá file)
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"
# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ===== Embedding (Gemini) =====
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "models/text-embedding-004")
GOOGLE_SERVICE_ACCOUNT_FILE = os.getenv(
    "GOOGLE_SERVICE_ACCOUNT_FILE",
    "/app/angelic-center-475116-s9-6a82606560f0.json",   # default cho Cloud
)
GSHEET_ID_CONSULTATIONS = os.getenv("GSHEET_ID_CONSULTATIONS", "")
# Upload
DATA_UPLOAD_MAX_MEMORY_SIZE = 104857600  # 100MB

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# MẶC ĐỊNH (local): lưu trong media/exports
LOCAL_EXPORTS_DIR = MEDIA_ROOT / "exports"

# Nếu có biến môi trường EXPORTS_DIR (trên Cloud Run) thì dùng,
# còn không thì dùng LOCAL_EXPORTS_DIR (trên local)
EXPORTS_DIR = Path(os.environ.get("EXPORTS_DIR", LOCAL_EXPORTS_DIR))

# Đảm bảo thư mục tồn tại
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Số dòng cho bản FAST (nhỏ) các bảng nhỏ
EXPORT_FAST_LIMIT = int(os.getenv("EXPORT_FAST_LIMIT", "1000"))

# Số phần chunk cho bảng Tourist (~3M) -> 20 phần ~ 150k/f (tuỳ dữ liệu)
TOURIST_EXPORT_NUM_PARTS = int(os.getenv("TOURIST_EXPORT_NUM_PARTS", "20"))
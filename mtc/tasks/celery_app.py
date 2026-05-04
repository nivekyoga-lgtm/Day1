from celery import Celery
from dotenv import load_dotenv
import os

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

app = Celery(
    "hr1_worker",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["tasks.celery_tasks"]  # ✔ lebih aman dari imports
)

app.conf.update(
    # =====================
    # TASK EXECUTION
    # =====================
    task_track_started=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,

    # =====================
    # RETRY & RELIABILITY
    # =====================
    task_default_retry_delay=10,
    task_max_retries=3,

    # =====================
    # SERIALIZATION
    # =====================
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",

    # =====================
    # TIMEOUT SAFETY
    # =====================
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,

    # =====================
    # BROKER SAFETY
    # =====================
    broker_connection_retry_on_startup=True,
    broker_connection_max_retries=10,

    # =====================
    # TIMEZONE
    # =====================
    timezone="Asia/Jakarta",
    enable_utc=True,

    # =====================
    # RESULT
    # =====================
    result_expires=3600,
)
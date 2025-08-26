import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from dotenv import load_dotenv
from db.models import Base, User, Role, Sub, Plan, Service
import logging

logger = logging.getLogger(__name__)

load_dotenv()

# Получение настроек из .env
DB_HOST = os.getenv('MYSQL_HOST')
DB_NAME = os.getenv('MYSQL_DATABASE')
DB_USER = os.getenv('MYSQL_USER')
DB_PASSWORD = os.getenv('MYSQL_ROOT_PASSWORD')

def init_db():
    # Подключаемся к серверу MySQL без указания базы данных
    admin_engine = create_engine(
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/",
        isolation_level="AUTOCOMMIT"
    )

    # Создаем базу данных если не существует
    with admin_engine.connect() as conn:
        result = conn.execute(text(f"SHOW DATABASES LIKE '{DB_NAME}'"))
        if not result.fetchone():
            conn.execute(text(f"CREATE DATABASE {DB_NAME}"))
            logger.info(f"Database {DB_NAME} created successfully")
        else:
            logger.warning(f"Database {DB_NAME} already exists")

    # Подключаемся к конкретной базе данных
    DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    engine = create_engine(
        DATABASE_URI,
        pool_size=20,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=3600
    )

    # Создаем все таблицы
    Base.metadata.create_all(engine)

    # Инициализируем начальные данные
    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        # Проверяем, есть ли уже данные в таблицах
        if not db.query(Role).count():
            roles = [
                Role(id=1, name="user"),
                Role(id=2, name="partner"),
                Role(id=3, name="admin")
            ]
            db.add_all(roles)

        if not db.query(Sub).count():
            subs = [
                Sub(id=1, name="free"),
                Sub(id=2, name="vip"),
                Sub(id=3, name="unlimited")
            ]
            db.add_all(subs)

        if not db.query(Plan).count():
            plans = [
                Plan(id=1, total_price=0, amount=7),
                Plan(id=2, total_price=250, amount=1),
                Plan(id=3, total_price=1350, amount=6),
                Plan(id=4, total_price=2400, amount=12)
            ]
            db.add_all(plans)

        if not db.query(Service).count():
            srvs = [
                Service(id=1, name="apple", enabled=True),
                Service(id=2, name="youtube", enabled=True),
                Service(id=3, name="yandex", enabled=True),
                Service(id=4, name="deezer", enabled=True),
                Service(id=5, name="spotify", enabled=True),
                Service(id=6, name="amazon", enabled=True),
            ]
            db.add_all(srvs)

        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Error initializing database: {str(e)}")
        raise
    finally:
        db.close()

    return engine

# Инициализируем базу данных при импорте модуля
engine = init_db()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

ScopedSession = scoped_session(SessionLocal)

def get_db():
    db = ScopedSession()
    try:
        yield db
    finally:
        db.close()
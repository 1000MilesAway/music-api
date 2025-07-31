import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from dotenv import load_dotenv
from db.models import Base, User, Role, Sub, Node, Plan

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
            print(f"Database {DB_NAME} created successfully")
        else:
            print(f"Database {DB_NAME} already exists")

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
                Plan(id=1, name="Демо", total_price=0, amount=7, month_price=0, sale=0),
                Plan(id=2, name="1 месяц", total_price=250, amount=1, month_price=250, sale=0),
                Plan(id=3, name="6 месяцев", total_price=1350, amount=6, month_price=225, sale=10),
                Plan(id=4, name="12 месяцев", total_price=2400, amount=12, month_price=200, sale=20)
            ]
            db.add_all(plans)

        if not db.query(Node).count():
            nodes = [
                Node(id=1, name="v1", ip_address="188.253.20.107", 
                     hostname="chapmanorange.space", panel_port="46403", 
                     web_path="bKFaTunIHMaurA7", login="6ScvgpoGkG", 
                     passw="4jwtZu7haw", country="LV", is_issuing=True),
            ]
            db.add_all(nodes)

        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Error initializing database: {str(e)}")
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
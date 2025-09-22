from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Table, create_engine, BigInteger, Uuid
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import List

import uuid

Base = declarative_base()

# user_services = Table(
#     'user_services',
#     Base.metadata,
#     Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
#     Column('service_id', Integer, ForeignKey('music_services.id', ondelete='CASCADE'), primary_key=True)
# )

class UserServices(Base):
    __tablename__ = 'user_services'
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    service_id = Column(Integer, ForeignKey('music_services.id', ondelete='CASCADE'), primary_key=True)


class Role(Base):
    __tablename__ = 'roles'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)

    users = relationship("User", back_populates="role_ref")

class Sub(Base):
    __tablename__ = 'subs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False)
    # prices = Column(String(255), ) # {1: 250, 3: , 6: 1350, 12: 2400}

    users = relationship("User", back_populates="sub_ref")

class Service(Base):
    __tablename__ = 'music_services'

    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)
    enabled = Column(Boolean )

    def __get_pydantic_core_schema_():
        return 

class Payment(Base):
    __tablename__ = 'payments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    plan_id = Column(Integer, ForeignKey('plans.id'))
    value = Column(Integer)
    currency = Column(String(5)) # RUB, USD...
    time = Column(DateTime, default=datetime.now)
    # sub_type = Column(String(50), nullable=False)
    amount = Column(Integer)

    plan_ref = relationship("Plan", back_populates="payments", foreign_keys=[plan_id])

class Plan(Base):
    __tablename__ = 'plans'

    id = Column(Integer, primary_key=True, nullable=False) 
    # name = Column(String(50)) # 1 месяц
    total_price = Column(Integer) # цена которую надо выставить юзеру
    amount = Column(Integer) # сколько месяцев добавить юзеру
    # month_price = Column(Float) # Цена для красоты
    # sale = Column(Float) # Скидка для красоты

    payments = relationship("Payment", back_populates="plan_ref")


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, nullable=False) #ID из телеги
    tg_id = Column(BigInteger)
    username = Column(String(50)) #Username из телеги (у кого то нету)

    role_id = Column(Integer, ForeignKey('roles.id', ondelete='SET DEFAULT'), nullable=False, default=1)
    sub_id = Column(Integer, ForeignKey('subs.id', ondelete='SET DEFAULT'), default=1)
    ref_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'))


    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    sub_expire = Column(DateTime)

    lang = Column(String(20))
    api_uses = Column(Integer, default=30)
    # enabled_services = Column(String((255)), default=str({"apple": 1, "youtube": 1, "yandex": 1, "deezer": 1, "spotify": 1})) # Старая реализация
    # enabled_services = Column(ARRAY(Integer), default=[1,2,3,4,5,6])
    # Связи
    payments = relationship("Payment")
    # ref_ref = relationship("User", foreign_keys=[ref_id])
    role_ref = relationship("Role", back_populates="users", foreign_keys=[role_id])
    sub_ref = relationship("Sub", back_populates="users", foreign_keys=[sub_id])
    enabled_services = relationship("Service", secondary="user_services", backref="users")

    

# class SearchQueries(Base):
#     __tablename__ = 'search_log'

#     id = Column(Integer, primary_key=True, nullable=False)
#     user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)

#     search_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)
#     url = Column(String(255))
#     media_type = Column(String(20))
#     success = Column(Boolean)

#     users = relationship("User")

class SearchHistory(Base):
    __tablename__ = 'search_history'
    
    id = Column(Uuid(), primary_key=True, default=uuid.uuid4)
    user_id = Column(Integer, ForeignKey('users.id', ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.now)
    expire_at = Column(DateTime, default=None)
    
    query = Column(String(255))
    media_type = Column(String(20))
    urls = Column(String(9999))
    title = Column(String(100))
    img = Column(String(255))
    
    accessible = Column(Boolean, default=True)
    
    
if __name__ == "__main__":
    engine = create_engine("sqlite:///myfile.db")
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    db = Session()

    new_user = User(id=***REMOVED***, node_id=1)
    db.add(new_user)
    db.commit()

    user = db.query(User).filter(User.id == ***REMOVED***).first()
    print(user)
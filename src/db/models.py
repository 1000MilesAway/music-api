from sqlalchemy import Column, Integer, Float, String, Boolean, DateTime, ForeignKey, Table, create_engine
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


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



class Payment(Base):
    __tablename__ = 'payments'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'))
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
    tg_id = Column(Integer, primary_key=True)
    username = Column(String(50)) #Username из телеги (у кого то нету)

    role_id = Column(Integer, ForeignKey('roles.id', ondelete='SET DEFAULT'), nullable=False, default=1)
    sub_id = Column(Integer, ForeignKey('subs.id', ondelete='SET DEFAULT'), default=None)
    ref_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'))


    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
    sub_expire = Column(DateTime)

    vless_key = Column(String(255))

    # Связи
    payments = relationship("Payment")
    role_ref = relationship("Role", back_populates="users", foreign_keys=[role_id])
    sub_ref = relationship("Sub", back_populates="users", foreign_keys=[sub_id])

    # ref_id_ref = relationship("User", back_populates="users", cascade=, foreign_keys=[ref_id])


if __name__ == "__main__":
    engine = create_engine("sqlite:///myfile.db")
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)
    db = Session()

    # # Добавляем базовые роли
    # if 1:#not db.query(Role).count():
    #     roles = [
    #         Role(id=1, name="admin"),
    #         Role(id=2, name="user"),
    #         Role(id=3, name="partner")
    #     ]
    #     db.add_all(roles)

    # # Добавляем типы подписок
    # if 1:#not db.query(Sub).count():
    #     subs = [
    #         Sub(id=1, name="free"),
    #         Sub(id=2, name="vip"),
    #         Sub(id=3, name="unlimited"),
    #         Sub(id=4, name="none")
    #     ]
    #     db.add_all(subs)
    
    # db.commit()

    conn = {"ip_address":"188.253.20.107","hostname": "https://chapmanorange.space", "panel_port": 46403, "login": "6ScvgpoGkG", "passw": "4jwtZu7haw", "web_path": "bKFaTunIHMaurA7", "is_issuing": True, "max_users": 500}
    new_node = Node(**conn)
    db.add(new_node)
    new_user = User(id=***REMOVED***, node_id=1)
    db.add(new_user)
    db.commit()

    user = db.query(User).filter(User.id == ***REMOVED***).first()
    print(user)
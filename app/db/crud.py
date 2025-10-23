from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import joinedload
from sqlalchemy import func
from db.models import  User, Role, Sub, Plan, Payment, Service, UserServices, SearchHistory
from db.database import get_db
from datetime import datetime, timedelta

import logging
import uuid
import json

logger = logging.getLogger(__name__)

# Инициализация базы данных
# engine = create_engine('sqlite:///myfile.db', echo=True)
# SessionLocal = scoped_session(sessionmaker(bind=engine))
SessionLocal = get_db

class CRUD:
    def __init__(self, session):
        self.session = session

    # ---------------------- User CRUD ----------------------
    def get_default_service_ids(self):
        default_services = self.session.query(Service).filter(
            Service.name.in_(["apple", "youtube", "yandex", "deezer", "spotify"]),
            Service.enabled == True
        ).all()
        
        return [service.id for service in default_services]
    
    def create_user(self, user_data: dict):
        try:
            ref_id = user_data.pop('ref_id', None)
            new_user = User(**user_data)
            self.session.add(new_user)

                        # Получаем дефолтные сервисы
            default_service_ids = self.get_default_service_ids()
            self.session.flush()
            
            # Добавляем связи с сервисами
            for service_id in default_service_ids:
                # Вставляем запись в таблицу связей
                stmt = UserServices(user_id=new_user.id, service_id=service_id)
                self.session.add(stmt)
            # self.session.commit()

            if ref_id:
                reffer = self.get_user_tg(ref_id)
                new_user.ref_id = reffer.id

            self.session.commit()
            return new_user
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating user: {str(e)}")
            return None

    def get_user(self, user_id: int):
        try:
            return self.session.query(User).options(joinedload(User.enabled_services)).filter(User.id == user_id).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def get_user_tg(self, user_id: int):
        try:
            return self.session.query(User).options(joinedload(User.enabled_services)).filter(User.tg_id == user_id).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def update_user_tg(self, user_id: int, update_data: dict):
        try:
            user = self.get_user_tg(user_id)
            if user:
                for key, value in update_data.items():
                    setattr(user, key, value)
                self.session.commit()
                return user
            return None
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating user: {str(e)}")
            return None
        
    def get_all_users(self):
        try:
            return self.session.query(User).all()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def update_user(self, user_id: int, update_data: dict):
        try:
            user = self.get_user(user_id)
            if user:
                for key, value in update_data.items():
                    setattr(user, key, value)
                self.session.commit()
                return user
            return None
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating user: {str(e)}")
            return None

    def delete_user(self, user_id: int):
        try:
            user = self.get_user(user_id)
            if user:
                self.session.delete(user)
                self.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error deleting user: {str(e)}")
            return False
        
    def user_minus_api_uses(self, user_id: int):
        try:
            user = self.get_user(user_id)
            
            uses = user.api_uses - 1
            setattr(user, 'api_uses', uses)
            self.session.commit()
            return user

        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating user: {str(e)}")
            return None
    # ------------------ Services CRUD ----------------------
    def get_enabled_services(self):
        try:
            sas = self.session.query(Service).filter(Service.enabled == True).all()
            return sas
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def create_service_user(self, user_id, srvc_id):
        try:
            srvc = UserServices(user_id=user_id, service_id=srvc_id)
            self.session.add(srvc)
            self.session.commit()
            return srvc
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating service relation: {str(e)}")
            return None

    def delete_service_user(self, user_id, srvc_id):
        try:
            user_service = self.session.query(UserServices).filter(
                UserServices.user_id == user_id,
                UserServices.service_id == srvc_id
            ).first()
            if user_service:
                self.session.delete(user_service)
                self.session.commit()
                return True
            else:
                logger.warning(f"Service relation not found for user_id {user_id} and service_id {srvc_id}")
                return False


        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error service relation: {str(e)}")
            return None

    # ---------------------- Role CRUD ----------------------
    def create_role(self, name: str):
        try:
            new_role = Role(name=name)
            self.session.add(new_role)
            self.session.commit()
            return new_role
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating role: {str(e)}")
            return None

    def get_role(self, role_id: int):
        try:
            return self.session.query(Role).filter(Role.id == role_id).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def get_role_by_name(self, name: str):
        try:
            return self.session.query(Role).filter(Role.name == name).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def get_all_roles(self):
        try:
            return self.session.query(Role).all()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None
        
    def update_role(self, role_id: int, new_name: str):
        try:
            role = self.get_role(role_id)
            if role:
                role.name = new_name
                self.session.commit()
                return role
            return None
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating role: {str(e)}")
            return None

    def delete_role(self, role_id: int):
        try:
            role = self.get_role(role_id)
            if role:
                self.session.delete(role)
                self.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error deleting role: {str(e)}")
            return False

    # ---------------------- Sub CRUD ----------------------
    def create_sub(self, name: str):
        try:
            new_sub = Sub(name=name)
            self.session.add(new_sub)
            self.session.commit()
            return new_sub
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating sub: {str(e)}")
            return None

    def get_sub(self, sub_id: int):
        return self.session.query(Sub).filter(Sub.id == sub_id).first()

    def get_sub_by_name(self, name: str):
        return self.session.query(Sub).filter(Sub.name == name).first()

    def get_all_subs(self):
        return self.session.query(Sub).all()

    def update_sub(self, sub_id: int, new_name: str):
        try:
            sub = self.get_sub(sub_id)
            if sub:
                sub.name = new_name
                self.session.commit()
                return sub
            return None
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating sub: {str(e)}")
            return None

    def delete_sub(self, sub_id: int):
        try:
            sub = self.get_sub(sub_id)
            if sub:
                self.session.delete(sub)
                self.session.commit()
                return True
            return False
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error deleting sub: {str(e)}")
            return False

    # ---------------------- Log Methods ---------------------------

    def create_log(self, user_id, query, media_type, urls: dict, img: str, title: str, expire, accessible=True):
        try:
            query = query.split("?")[0]
            new_log = SearchHistory(user_id=user_id, 
                                    query=query, 
                                    media_type=media_type, 
                                    urls=json.dumps(urls), 
                                    img=img, 
                                    title=title,
                                    expire_at=expire,
                                    accessible=accessible)
            self.session.add(new_log)
            self.session.commit()
            return new_log
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error logging to db: {str(e)}")
            return None

    def create_log_no_user(self, query, media_type, urls: dict, img: str, title: str, expire, accessible=True):
        try:
            query = query.split("?")[0]
            new_log = SearchHistory(query=query, 
                                    media_type=media_type, 
                                    urls=json.dumps(urls), 
                                    img=img, 
                                    title=title,
                                    expire_at=expire,
                                    accessible=accessible)
            self.session.add(new_log)
            self.session.commit()
            return new_log
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error logging to db: {str(e)}")
            return None

    def get_share_urls(self, urls_uuid: str):
        try:
            return self.session.query(SearchHistory).filter(SearchHistory.id == uuid.UUID(urls_uuid)).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error getting share links: {str(e)}")
            return None 
        
        
    # def daily_log(self):
    #     try:
    #         day_ago = datetime.now() - timedelta(days=1)
    #         new_log = self.session.query(SearchQueries).filter(SearchQueries.search_time >= day_ago).all()
    #         return new_log
    #     except SQLAlchemyError as e:
    #         self.session.rollback()
    #         logger.error(f"Error getting loggs: {str(e)}")
    #         return None
    # ---------------------- Advanced Methods ----------------------
    def is_search_available(self, user_id: int):
        try:
            user = self.get_user(user_id)
            if user.sub_id > 1:
                return True
            if user.api_uses > 0:
                return True
            return False
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error: {str(e)}")
            return False
     
    def change_user_role(self, user_id: int, role_id: int):
        return self.update_user(user_id, {"role_id": role_id})

    def change_user_subscription(self, user_id: int, sub_id: int):
        return self.update_user(user_id, {"sub_id": sub_id})

    def get_users_by_role(self, role_id: int):
        return self.session.query(User).filter(User.role_id == role_id).all()

    def get_users_by_sub(self, sub_id: int):
        return self.session.query(User).filter(User.sub_id == sub_id).all()
    
    def get_all_plans(self):
        try:
            return self.session.query(Plan).filter(Plan.total_price > 0).all()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error updating node: {str(e)}")
            return None

    def get_plan_by_id(self, plan_id: int):
        try:
            return self.session.query(Plan).filter(Plan.id == plan_id).first()
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error getting plan: {str(e)}")
            return False
        
    def create_payment(self, data: dict):
        try:
            new_payment = Payment(**data)
            self.session.add(new_payment)
            self.session.commit()
            return new_payment
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating payment: {str(e)}")
            return None

    def create_share_urls(self, user_id: int, urls: dict, img: str,  expire):
        try:
            new_payment = ShareLinks(user_id=user_id, urls=json.dumps(urls), img=img, expire_at=expire)
            self.session.add(new_payment)
            self.session.commit()
            return new_payment
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error creating share links: {str(e)}")
            return None
    

    def close(self):
        self.session.close()

# Пример использования
if __name__ == "__main__":
    crud = CRUD()
    
    # Инициализация базовых данных
    if not crud.get_role_by_name("admin"):
        roles = [
            {"id": 1, "name": "admin"},
            {"id": 2, "name": "user"},
            {"id": 3, "name": "partner"}
        ]
        for role in roles:
            crud.create_role(role)
    
    if not crud.get_sub_by_name("free"):
        subs = [
            {"id": 1, "name": "free"},
            {"id": 2, "name": "vip"},
            {"id": 3, "name": "unlimited"},
            {"id": 4, "name": "none"}
        ]
        for sub in subs:
            crud.create_sub(sub)

    
    # Создание пользователя
    user_data = {
        "id": 123456789,
        "username": "test_user",
        "role_id": 2,
        "sub_id": 2,
    }
    user = crud.create_user(user_data)
    
    # Примеры использования
    print("User created:", user.username)
    
    # Обновление пользователя
    crud.update_user(user.id, {"username": "updated_user"})
    updated_user = crud.get_user(user.id)
    print("Updated username:", updated_user.username)
    
    # Получение пользователей по роли
    users = crud.get_users_by_role(2)
    print(f"Users with role 'user': {[u.username for u in users]}")
    
    # Удаление
    crud.delete_user(user.id)
    print("User deleted")
    
    crud.close()
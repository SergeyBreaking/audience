from datetime import datetime, timedelta
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine, desc, asc, DateTime, String, Integer, or_, cast, Column, Integer, ForeignKey, \
    Float, JSON, Boolean, TEXT
from contextlib import contextmanager
from config.config import *
from sqlalchemy.sql import func
import json

# DB Spartak_shop for promocodes

db_url_spartak_shop = 'postgresql://spartak_shop:MtgweSPnVvFQ3Zm43442ksegqTPZj@94.124.78.52:5433/spartak_shop'
engine_sp_shop = create_engine(db_url_spartak_shop, pool_size=50, max_overflow=20, pool_recycle=300, pool_pre_ping=True)
Session_spartak_shop = sessionmaker(bind=engine_sp_shop)
Spartak_shop = declarative_base()


@contextmanager
def session_scope_spartak_shop():
    session = Session_spartak_shop()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()


class Promocode(Spartak_shop):
    __tablename__ = 'promocodes'
    id_promocode = Column(Integer, primary_key=True)
    promocode = Column(String(200), unique=True, nullable=False)
    discount = Column(Integer, nullable=False)
    active_uses = Column(Integer, nullable=False)
    uses = Column(Integer, nullable=False)
    t = Column(Boolean, default=False)
    m = Column(Boolean, default=False)
    d = Column(Boolean, default=False)
    c = Column(Boolean, default=False)

# DB Spartak_shop for promocodes
Session = sessionmaker()
Base = declarative_base()
engine = create_engine(
    k_config['db_config'],
    pool_pre_ping=True,
    pool_recycle=300
)
Session.configure(bind=engine)
session = Session()


@contextmanager
def session_scope():
    session = Session()
    try:
        yield session
        session.commit()
    except:
        session.rollback()
        raise
    finally:
        session.close()


class OptionModel(Base):
    __tablename__ = "option"

    id = Column(Integer, primary_key=True)
    name = Column(String(500), default='')
    value = Column(String(500), default='')

    @staticmethod
    def get_option(name):
        with session_scope() as session:
            if not session.query(OptionModel).filter_by(name=str(name)).first():
                return False

            return session.query(OptionModel).filter_by(name=str(name)).first().value

    @staticmethod
    def set_option(name, value):
        with session_scope() as session:
            if not session.query(OptionModel).filter_by(name=str(name)).first():
                u = OptionModel(
                    name=name,
                    value=value
                )
                session.add(u)
                session.commit()
                return u

            session.query(OptionModel).filter_by(name=str(name)).update({'value': value})
            session.commit()


class UserModel(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True)
    name = Column(String(555), default='')
    user_id = Column(String(555), default='')
    user_session = Column(String(555), default='')
    user_info = Column(JSON, default={})
    sex = Column(String, default='отсутствует')
    age = Column(Integer, default=0)
    verified = Column(Boolean, default=False)
    is_admin = Column(Integer, default=0)
    date_create = Column(DateTime(timezone=True), default='')
    date_continue = Column(DateTime(timezone=True), default=func.now())
    user_block = Column(String(555), default='')

    @staticmethod
    def get_user_from_name(name):
        with session_scope() as session:
            user = session.query(UserModel).filter_by(name=name).first()
            if not user:
                return False

            return UserModel.get_user_info(user)

    @staticmethod
    def get_user(user_id, name=False):
        with session_scope() as session:
            user = session.query(UserModel).filter_by(user_id=str(user_id)).first()
            if not user:
                u = UserModel(
                    name=str(name),
                    user_id=str(user_id),
                    date_create=datetime.now(),
                    user_block='0'
                )
                session.add(u)
                session.commit()
                return UserModel.get_user_info(u)
            else:
                return UserModel.get_user_info(user)

    @staticmethod
    def get_user_send():
        with session_scope() as session:
            users = session.query(UserModel).all()

            users_send = list()
            for user in users:
                if user.last_message_id != '':
                    users_send.append(UserModel.get_user_info(user))

            return users_send

    @staticmethod
    def get_admins():
        with session_scope() as session:
            users = session.query(UserModel).filter_by(is_admin=1).all()
            users_array = list()

            for user in users:
                users_array.append(UserModel.get_user_info(user))

            return users_array

    @staticmethod
    def set_user_admin(name):
        with session_scope() as session:
            user = session.query(UserModel).filter_by(name=name).first()
            if not user:
                return False
            else:
                session.query(UserModel).filter_by(name=name).update({
                    'is_admin': 1
                })
                return True

    @staticmethod
    def remove_user_admin(name):
        with session_scope() as session:
            user = session.query(UserModel).filter_by(name=name).first()
            if not user:
                return False
            else:
                session.query(UserModel).filter_by(name=name).update({
                    'is_admin': 0
                })
                return True

    @staticmethod
    def clear_user(id):
        with session_scope() as session:
            session.query(UserModel).filter_by(id=id).update({
                'last_chat_id': '',
                'last_message_id': '',
                'user_messages': ''
            })
            session.commit()

    @staticmethod
    def set_session(id, session_val):
        with session_scope() as session:
            session.query(UserModel).filter_by(id=id).update({
                'user_session': session_val
            })
            session.commit()

    @staticmethod
    def get_user_info(user):
        return {
            'id': user.id,
            'name': user.name,
            'user_id': user.user_id,
            'user_session': user.user_session,
            'user_info': user.user_info,
            'is_admin': user.is_admin,
            'date_create': user.date_create,
            'date_continue': user.date_continue,
            'age': user.age,
            'sex': user.sex,
            'verified': user.verified,
            'user_block': user.user_block
        }

    @staticmethod
    def set_field(user_id, name, value, is_json=False):
        with session_scope() as session:
            if is_json:
                value_main = UserModel.get_field(user_id, name, is_json=True)
                value_main[is_json] = value
                value = json.dumps(value_main, ensure_ascii=False)

            session.query(UserModel).filter_by(id=int(user_id)).update({
                name: value
            })
            session.commit()

    @staticmethod
    def get_field(user_id, name, is_json=False):
        with session_scope() as session:
            user = session.query(UserModel).filter_by(id=int(user_id)).first()
            if user:
                try:
                    if is_json:
                        return json.loads(UserModel.get_user_info(user)[name])
                    else:
                        return UserModel.get_user_info(user)[name]
                except:
                    return


class MessagesModel(Base):
    __tablename__ = "message"

    id = Column(Integer, primary_key=True)
    order_id = Column(String(555), default='')
    message_id = Column(String(555), default='')
    reply_message_id = Column(String(555), default='')
    user_id = Column(String(555), default='')
    message_text = Column(TEXT, default='')
    message_text_receipt = Column(TEXT, default='')
    video = Column(String(555), default='')
    video_receipt = Column(String(555), default='')
    audio = Column(String(555), default='')
    audio_receipt = Column(String(555), default='')
    reply_id = Column(String(555), default='')
    pay_status = Column(Integer, default=-1)
    tarif_id = Column(Integer, default=0)
    date_create = Column(DateTime(timezone=True), default=func.now())

    @staticmethod
    def create_message(order_id, message_id, user_id, message_text, tarif_id, video='', audio=''):
        with session_scope() as session:
            message = MessagesModel(
                order_id=order_id,
                message_id=str(message_id),
                user_id=str(user_id),
                message_text=message_text,
                video=video,
                audio=audio,
                tarif_id=tarif_id
            )
            session.add(message)
            session.commit()

            return MessagesModel.get_info(message)

    @staticmethod
    def get_all():
        with session_scope() as session:
            messages = session.query(MessagesModel).order_by(MessagesModel.id).all()
            messages_arr = []

            for message in messages:
                messages_arr.append(MessagesModel.get_info(message))

            return messages_arr

    @staticmethod
    def get_message(message_id=None):
        with session_scope() as session:
            message = session.query(MessagesModel).filter_by(message_id=message_id).first()
            if not message:
                return False

            return MessagesModel.get_info(message)

    @staticmethod
    def get_message_order_id(order_id=None):
        with session_scope() as session:
            message = session.query(MessagesModel).filter_by(order_id=order_id).first()
            if not message:
                return False

            return MessagesModel.get_info(message)

    @staticmethod
    def get_message_reply_message_id(reply_message_id):
        with session_scope() as session:
            message = session.query(MessagesModel).filter_by(reply_message_id=str(reply_message_id)).first()
            if not message:
                return False

            return MessagesModel.get_info(message)

    @staticmethod
    def get_messages_process(pay_status):
        with session_scope() as session:
            messages = session.query(MessagesModel).filter_by(pay_status=pay_status).all()
            messages_end = list()

            for message in messages:
                messages_end.append(MessagesModel.get_info(message))

            return messages_end

    @staticmethod
    def get_info(obj):
        return {
            'id': obj.id,
            'order_id': obj.order_id,
            'message_id': obj.message_id,
            'reply_message_id': obj.reply_message_id,
            'user_id': obj.user_id,
            'message_text': obj.message_text,
            'message_text_receipt': obj.message_text_receipt,
            'reply_id': obj.reply_id,
            'pay_status': obj.pay_status,
            'video': obj.video,
            'video_receipt': obj.video_receipt,
            'audio': obj.audio,
            'audio_receipt': obj.audio_receipt,
            'tarif_id': obj.tarif_id,
            'date_create': obj.date_create
        }

    @staticmethod
    def set_field(user_id, name, value, is_json=False):
        with session_scope() as session:
            if is_json:
                value_main = MessagesModel.get_field(int(user_id), name, is_json=True)
                value_main[is_json] = value
                value = json.dumps(value_main, ensure_ascii=False)

            session.query(MessagesModel).filter_by(id=int(user_id)).update({
                name: value
            })
            session.commit()

    @staticmethod
    def get_field(user_id, name, is_json=False):
        with session_scope() as session:
            user = session.query(MessagesModel).filter_by(id=int(user_id)).first()
            if user:
                try:
                    if is_json:
                        return json.loads(MessagesModel.get_user_info(user)[name])
                    else:
                        return MessagesModel.get_user_info(user)[name]
                except:
                    return


UserModel.metadata.create_all(engine)
OptionModel.metadata.create_all(engine)
MessagesModel.metadata.create_all(engine)

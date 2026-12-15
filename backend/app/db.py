from datetime import datetime,timezone
from sqlalchemy import create_engine,ForeignKey,String,Text,DateTime,Boolean,Index
from sqlalchemy.orm import DeclarativeBase,Mapped,mapped_column,sessionmaker
from .config import settings
def now(): return datetime.now(timezone.utc)
class Base(DeclarativeBase): pass
class Visitor(Base):
    __tablename__='visitors'
    id:Mapped[str]=mapped_column(String(36),primary_key=True)
class Admin(Base):
    __tablename__='admins'
    username:Mapped[str]=mapped_column(String(64),primary_key=True)
    password_hash:Mapped[str]=mapped_column(Text)
class Session(Base):
    __tablename__='sessions'
    token_hash:Mapped[str]=mapped_column(String(64),primary_key=True)
    visitor_id:Mapped[str]=mapped_column(ForeignKey('visitors.id'))
    admin_name:Mapped[str|None]=mapped_column(ForeignKey('admins.username'),nullable=True)
    csrf:Mapped[str]=mapped_column(String(64))
    expires_at:Mapped[datetime]=mapped_column(DateTime(timezone=True))
class Comment(Base):
    __tablename__='comments'
    id:Mapped[str]=mapped_column(String(36),primary_key=True)
    topic:Mapped[str]=mapped_column(String(16))
    visitor_id:Mapped[str]=mapped_column(ForeignKey('visitors.id'))
    parent_id:Mapped[str|None]=mapped_column(ForeignKey('comments.id'),nullable=True)
    nickname:Mapped[str]=mapped_column(String(32))
    content:Mapped[str]=mapped_column(Text)
    author:Mapped[bool]=mapped_column(Boolean,default=False)
    hidden:Mapped[bool]=mapped_column(Boolean,default=False)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    __table_args__=(Index('comments_topic_time','topic','created_at'),)
class RateLimit(Base):
    __tablename__='rate_limits'
    key:Mapped[str]=mapped_column(String(128),primary_key=True)
    count:Mapped[int]=mapped_column(default=0)
    resets_at:Mapped[datetime]=mapped_column(DateTime(timezone=True))
engine=create_engine(settings.database_url,pool_pre_ping=True)
SessionLocal=sessionmaker(engine,expire_on_commit=False)
def get_db():
    with SessionLocal() as db: yield db

import secrets,hashlib,uuid
from datetime import timedelta,timezone
from fastapi import Depends,Request,Response,HTTPException
from sqlalchemy.orm import Session as DB
from sqlalchemy.dialects.postgresql import insert
from .db import get_db,Visitor,Session,RateLimit,now
from .config import settings
COOKIE='mayuan_session'
def utc(value): return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value
def budget(db,key,limit,seconds):
    # Upsert prevents concurrent first requests from bypassing the counter.
    if db.bind.dialect.name=='postgresql':
        db.execute(insert(RateLimit).values(key=key,count=0,resets_at=now()+timedelta(seconds=seconds)).on_conflict_do_nothing())
    elif not db.get(RateLimit,key):
        db.add(RateLimit(key=key,count=0,resets_at=now()+timedelta(seconds=seconds)));db.flush()
    row=db.scalar(__import__('sqlalchemy').select(RateLimit).where(RateLimit.key==key).with_for_update())
    if utc(row.resets_at)<=now(): row.count=0;row.resets_at=now()+timedelta(seconds=seconds)
    if row.count>=limit: raise HTTPException(429,'操作过于频繁，请稍后再试')
    row.count+=1;db.commit()
def identity(request:Request,response:Response,db:DB=Depends(get_db)):
    token=request.cookies.get(COOKIE,'')
    s=db.get(Session,hashlib.sha256(token.encode()).hexdigest()) if token else None
    if s and utc(s.expires_at)>now():return s
    budget(db,'session:'+(request.client.host if request.client else 'unknown'),60,600)
    v=Visitor(id=str(uuid.uuid4()));db.add(v);db.flush()
    token=secrets.token_urlsafe(32)
    s=Session(token_hash=hashlib.sha256(token.encode()).hexdigest(),visitor_id=v.id,csrf=secrets.token_urlsafe(32),expires_at=now()+timedelta(days=30))
    db.add(s);db.commit();set_cookie(response,token,30*86400);return s
def set_cookie(response,token,age):response.set_cookie(COOKIE,token,max_age=age,httponly=True,secure=settings.cookie_secure,samesite='lax',path='/')
def writable(request:Request,s:Session=Depends(identity)):
    if request.headers.get('origin')!=settings.public_origin or not secrets.compare_digest(request.headers.get('x-csrf-token',''),s.csrf):raise HTTPException(403,'请求来源或会话校验失败')
    return s
def admin(s:Session=Depends(writable)):
    if not s.admin_name:raise HTTPException(403,'需要作者登录')
    return s

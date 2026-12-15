import uuid,secrets,hashlib
from datetime import timedelta
from fastapi import FastAPI,Depends,HTTPException,Query,Response,Request
from sqlalchemy import select,func
from sqlalchemy.orm import Session as DB
from pwdlib import PasswordHash
from .db import get_db,Session,Admin,Comment,now
from .security import identity,writable,admin,budget,set_cookie,COOKIE
from .schemas import CommentInput,LoginInput
from .config import settings
app=FastAPI(title='马原知识分享 API')
passwords=PasswordHash.recommended()
DUMMY=passwords.hash(secrets.token_urlsafe(24))
def valid_topic(topic):
    if topic not in {'01','02','03'}:raise HTTPException(404,'专题不存在')
def output(c,s):return dict(id=c.id,parent_id=c.parent_id,nickname=c.nickname,content=c.content,author=c.author,hidden=c.hidden,created_at=c.created_at.isoformat(),can_delete=bool(s.admin_name or c.visitor_id==s.visitor_id))
@app.get('/api/health')
def health(db:DB=Depends(get_db)):
    db.execute(select(1));return {'status':'ok'}
@app.get('/api/session')
def session(s:Session=Depends(identity)):return {'csrf_token':s.csrf,'is_admin':bool(s.admin_name)}
@app.get('/api/topics/{topic}/comments')
def listing(topic:str,offset:int=Query(0,ge=0),limit:int=Query(20,ge=1,le=50),s:Session=Depends(identity),db:DB=Depends(get_db)):
    valid_topic(topic);filters=[Comment.topic==topic,Comment.parent_id.is_(None)]
    if not s.admin_name:filters.append(Comment.hidden==False)
    total=db.scalar(select(func.count()).select_from(Comment).where(*filters))
    roots=list(db.scalars(select(Comment).where(*filters).order_by(Comment.created_at.desc(),Comment.id).offset(offset).limit(limit)))
    replies=list(db.scalars(select(Comment).where(Comment.parent_id.in_([c.id for c in roots]),Comment.hidden==False).order_by(Comment.created_at))) if roots else []
    return {'total':total,'items':[{**output(c,s),'replies':[output(r,s) for r in replies if r.parent_id==c.id]} for c in roots]}
@app.post('/api/topics/{topic}/comments',status_code=201)
def post(topic:str,body:CommentInput,s:Session=Depends(writable),db:DB=Depends(get_db)):
    valid_topic(topic);budget(db,'comment:'+s.visitor_id,1,20)
    c=Comment(id=str(uuid.uuid4()),topic=topic,visitor_id=s.visitor_id,nickname='作者' if s.admin_name else body.nickname,content=body.content,author=bool(s.admin_name))
    db.add(c);db.commit();return output(c,s)
@app.delete('/api/comments/{cid}',status_code=204)
def delete(cid:str,s:Session=Depends(writable),db:DB=Depends(get_db)):
    c=db.get(Comment,cid)
    if not c:raise HTTPException(404,'评论不存在')
    if not s.admin_name and s.visitor_id!=c.visitor_id:raise HTTPException(403,'无权删除')
    db.query(Comment).filter(Comment.parent_id==cid).delete(synchronize_session=False)
    db.delete(c);db.commit()
@app.post('/api/comments/{cid}/reply',status_code=201)
def reply(cid:str,body:CommentInput,s:Session=Depends(admin),db:DB=Depends(get_db)):
    p=db.get(Comment,cid)
    if not p or p.parent_id:raise HTTPException(404,'原评论不存在')
    budget(db,'comment:'+s.visitor_id,1,20)
    c=Comment(id=str(uuid.uuid4()),topic=p.topic,visitor_id=s.visitor_id,parent_id=p.id,nickname='作者',content=body.content,author=True)
    db.add(c);db.commit();return output(c,s)
@app.post('/api/comments/{cid}/visibility')
def visibility(cid:str,hidden:bool,s:Session=Depends(admin),db:DB=Depends(get_db)):
    c=db.get(Comment,cid)
    if not c:raise HTTPException(404,'评论不存在')
    c.hidden=hidden;db.commit();return {'hidden':hidden}
@app.post('/api/admin/login')
def login(body:LoginInput,request:Request,response:Response,s:Session=Depends(writable),db:DB=Depends(get_db)):
    budget(db,'login-ip:'+(request.client.host if request.client else 'unknown'),20,600)
    configured=settings.admin_username.strip()
    if not configured:raise HTTPException(503,'作者登录尚未配置')
    budget(db,'login-user:'+hashlib.sha256(configured.encode()).hexdigest(),5,600)
    a=db.get(Admin,configured)
    ok=passwords.verify(body.password,a.password_hash if a else DUMMY)
    if not a or not ok or not secrets.compare_digest(body.username.encode(),configured.encode()):raise HTTPException(401,'密码或者用户名错误')
    token=secrets.token_urlsafe(32)
    replacement=Session(token_hash=hashlib.sha256(token.encode()).hexdigest(),visitor_id=s.visitor_id,admin_name=a.username,csrf=secrets.token_urlsafe(32),expires_at=now()+timedelta(hours=8))
    db.delete(s);db.add(replacement);db.commit();set_cookie(response,token,28800)
    return {'csrf_token':replacement.csrf,'is_admin':True}
@app.post('/api/admin/logout')
def logout(response:Response,s:Session=Depends(writable),db:DB=Depends(get_db)):
    db.delete(s);db.commit();response.delete_cookie(COOKIE,path='/');return {'ok':True}

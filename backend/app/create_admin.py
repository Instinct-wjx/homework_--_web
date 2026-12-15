import getpass
from pwdlib import PasswordHash
from .db import SessionLocal,Admin
if __name__=='__main__':
    name=input('作者用户名: ').strip();password=getpass.getpass('作者密码（至少12位）: ')
    if not name or len(name)>64 or len(password)<12:raise SystemExit('用户名或密码不符合要求')
    with SessionLocal() as db:
        if db.get(Admin,name):raise SystemExit('账号已存在')
        db.add(Admin(username=name,password_hash=PasswordHash.recommended().hash(password)));db.commit()

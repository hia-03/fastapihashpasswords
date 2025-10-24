import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Response,Request
from .schemas import *
from sqlalchemy.orm import Session
from db_config import get_my_db
from .helpers import *
from .models import UserModel,SessionModel

account_app = APIRouter()



@account_app.post("/register")
async def register_view(user_data:UserSchema,db:Session = Depends(get_my_db)):
    hashed_password = hash_password(user_data.password)
    user =  UserModel(username = user_data.username,email=user_data.email,password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return f'User created succesfully'



@account_app.post("/login")
async def login_view(user_data:LoginSchema,response:Response,db:Session = Depends(get_my_db)):
    user = authenticate(user_data.username,user_data.password)
    if not user:
        raise ValueError('Inxel odam nest')

    session_id = db.query(SessionModel).filter(SessionModel.user_id == user.id).first()

    if not session_id:
        token = str(uuid.uuid4())
        session = SessionModel(token=token,user_id=user.id)
        db.add(session)
        db.commit()

        response.set_cookie(key="session_key",value=token,httponly=True)

        return f'Loged succesfully'


@account_app.post("/logout")
async def logout_view(response:Response,request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")

    if session_key:
        session = db.query(SessionModel).filter(SessionModel.token == session_key).first()
        if session:
            db.delete(session)
            db.commit()
        response.delete_cookie(key="session_key")
        return f"Coockie deleted succesfully"
    return f'Your are logged '


@account_app.get("/profile")
async def profile_view(request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")

    if not session_key:
        raise ValueError('Vi ne avtorizovanie')
    
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()

    if not session:
        raise ValueError('Vi ne avtorizovanie')
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()

    dct = {
        "id":user.id,
        "username":user.username,
        "email":user.email,
        "role":user.role
    }

    return dct


@account_app.get("/users")
async def profile_view(request:Request,db:Session = Depends(get_my_db)):
    session_key = request.cookies.get("session_key")

    if not session_key:
        raise ValueError('Vi ne avtorizovanie')
    
    session = db.query(SessionModel).filter(SessionModel.token == session_key).first()

    if not session:
        raise ValueError('Vi ne avtorizovanie')
    
    user = db.query(UserModel).filter(UserModel.id == session.user_id).first()

    if user.role != "admin":
        raise ValueError("Vi ne admin tolko admin mozhet uvidet list polzovatelya")
    
    users = db.query(UserModel).all()
    lis = []

    for i in users:
        dct = {
            "id":i.id,
            "username":i.username,
            "email":i.email,
            "role":i.role
        }
        lis.append(dct)

        
    return lis
        
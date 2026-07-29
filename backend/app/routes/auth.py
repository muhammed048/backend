from flask import Blueprint, request
from app.models import User,db
from werkzeug.security import generate_password_hash,check_password_hash
from flask_jwt_extended import create_access_token

auth_bp= Blueprint('auth', __name__)

@auth_bp.route('/api/register',methods=['POST'])
def register():
        data= request.get_json()
        if not data.get('name') or not data.get('password'):
            return {"error":"Username or passowrd field is empty"},422

        existing_user= User.query.filter_by(name=data.get('name')).first()
        if existing_user:
            return {"error":"User already Exist"},409
        
        hashed=generate_password_hash(data.get('password'))
        new_user= User(name=data.get('name'), password=hashed)

        db.session.add(new_user)
        db.session.commit()

        return {"status":"User created successfully","user_id": new_user.id},201

@auth_bp.route('/api/login',methods=['POST'])
def login():
     data= request.get_json()
     if not data.get('name') or not data.get('password'):
            return {"error":"Username or passowrd field is empty"},422
     
     existing_user= User.query.filter_by(name=data.get('name')).first()
     if not existing_user or not check_password_hash(existing_user.password, data.get('password')):
           return {"error":"wrong credentials"},401
     
     access_tok= create_access_token(identity=str(existing_user.id))
     
     return {"status":"login success","access_token":access_tok},200
     
     
      

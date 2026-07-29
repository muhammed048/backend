from flask import Blueprint,request
from flask_jwt_extended import jwt_required,get_jwt_identity
from app.models import db, CollegeTask
from datetime import datetime

tasks_bp= Blueprint('CollegeTasks',__name__)
@tasks_bp.route('/api/CollegeTasks',methods=['POST'])
@jwt_required()
def create_task():
    curr_id= get_jwt_identity()
    data= request.get_json()

    if not data.get('task') or not data.get('type'):
        return {"error": "Field empty"},422
    try:
        parsed_date= datetime.strptime(data.get("deadline"),"%d-%m-%Y").date()
    except ValueError:
        return {"error": "Invalid date format. Use DD-MM-YYYY"}, 400
        
    new_task=CollegeTask(
        user_id=curr_id,
        task= data.get('task'),
        type= data.get('type'),
        status= data.get('status'),
        deadline= parsed_date
    )

    db.session.add(new_task)
    db.session.commit()

    return{"status":"task created succesfully"},201

@tasks_bp.route('/api/CollegeTasks',methods=['GET'])
@jwt_required()
def get_tasks():
    curr_id= get_jwt_identity()
    tasks= CollegeTask.query.filter_by(user_id=curr_id).all()

    if not tasks:
        return {"status":"no tasks listed"},200
    tasks_list=[{
        "id": t.taskId,
        "task": t.task,
        "type": t.type,
        "status": t.status,
        "deadline":t.deadline.strftime("%d-%m-%Y"),
        "last_worked": t.last_worked.isoformat()
    }for t in tasks]
    return{"tasks":tasks_list},200

@tasks_bp.route('/api/CollegeTask/<int:id>',methods=['PUT'])
@jwt_required()
def update_task(id):
    curr_id= get_jwt_identity()
    data= request.get_json()

    task= CollegeTask.query.filter_by(taskId=id, user_id=curr_id).first()
    if not task:
        return {"error":"Task not found"},404
    
    if data.get('task'):
        task.task = data.get('task')
    if data.get('status'):
        task.status= data.get('status')
    db.session.commit()

    return {"status":"Task updated succesfully"},200


@tasks_bp.route('/api/CollegeTasks/<int:id>', methods=['DELETE'])
@jwt_required()
def deleteTask(id):
    curr_id= get_jwt_identity()
    task=CollegeTask.query.filter_by(taskId=id, user_id=curr_id).first()

    if not task:
        return{"error":"Task not found"},404
    db.session.delete(task)
    db.session.commit()

    return{"status":"Task deleted succesfully"},200
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, LogEntry
from datetime import date

logs_bp= Blueprint('logs',__name__)
@logs_bp.route('/api/logs',methods=['POST'])
@jwt_required()
def create_log():
    curr_id=get_jwt_identity()
    data= request.get_json()

    if not data.get('what_i_did'):
        return {"error":"Field empty"},422
    
    new_log=LogEntry(
        user_id=curr_id,
        what_i_did=data.get('what_i_did'),
        what_i_struggled=data.get('what_i_struggled'),
        log_date=data.get('log_date',date.today())
    )

    db.session.add(new_log)
    db.session.commit()

    return {"status":"Log created successfully","log_id":new_log.logId},201

@logs_bp.route('/api/logs',methods=['GET'])
@jwt_required()
def get_logs():
    curr_id= get_jwt_identity()
    logs= LogEntry.query.filter_by(user_id=curr_id).all()
    
    if not logs:
        return {"error":"no logs for the user"},204

    log_list=[{
        "id": log.logId,
        "what_i_did": log.what_i_did,
        "what_i_struggled":log.what_i_struggled,
        "log_date": str(log.log_date),
        "created_at": str(log.created_at)
    } for log in logs]

    return {"logs":log_list},200

@logs_bp.route('/api/logs/<int:log_id>',methods=['PUT'])
@jwt_required()
def update_logs(log_id):
    curr_id=get_jwt_identity()
    data= request.get_json()

    log = LogEntry.query.filter_by(logId=log_id,user_id=curr_id).first()

    if not log:
        return {"error":"Log entry not foud"},404
    log.what_i_did= data.get('what_i_did',log.what_i_did)
    log.what_i_struggled= data.get('what_i_struggled',log.what_i_struggled)
    
    if 'log_date' in data:
        log.log_date = data.get('log_date')

    db.session.commit()
    return {"status":"Log updated succesfully"},200

@logs_bp.route('/api/logs/<int:log_id>', methods=['DELETE'])
@jwt_required()
def delete_log(log_id):
    curr_id = get_jwt_identity()

    log = LogEntry.query.filter_by(logId=log_id, user_id=curr_id).first()

    if not log:
        return {"error": "Log entry not found"}, 404
    db.session.delete(log)
    db.session.commit()

    return {"status": "Log deleted successfully"}, 200
    




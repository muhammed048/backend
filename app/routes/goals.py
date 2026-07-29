from flask import Blueprint,request
from flask_jwt_extended import jwt_required,get_jwt_identity
from app.models import db, LearningGoal
from datetime import datetime,timezone

goals_bp= Blueprint('LearningGoal',__name__)
@goals_bp.route('/api/goals',methods=['POST'])
@jwt_required()
def create_goals():
    curr_id= get_jwt_identity()
    data= request.get_json()

    if not data.get('describe') or not data.get('roi_tag'):
        return {"error": "Field empty"},422
    new_task=LearningGoal(
        user_id=curr_id,
        describe= data.get('describe'),
        roi_tag= data.get('roi_tag'),
        progress= data.get('progress',0),
    )

    db.session.add(new_task)
    db.session.commit()
    return {"status": "Learning goal created successfully"}, 201

@goals_bp.route('/api/goals',methods=['GET'])
@jwt_required()
def get_goals():
    curr_id= get_jwt_identity()
    goals= LearningGoal.query.filter_by(user_id=curr_id).all()

    if not goals:
        return {"error": "No goals listed"},200
    goals_list= [{
        "id": g.id,
        "describe": g.describe,
        "progress": g.progress,
        "roi_tag": g.roi_tag.value if hasattr(g.roi_tag, 'value') else g.roi_tag,
        "last_worked": g.last_worked.isoformat()
    } for g in goals]
    return {"goals": goals_list}, 200

@goals_bp.route('/api/goals/<int:id>', methods=['PUT'])
@jwt_required()
def update_goal_progress(id):
    curr_id = get_jwt_identity()
    data = request.get_json()

    goal = LearningGoal.query.filter_by(id=id, user_id=curr_id).first()
    if not goal:
        return {"error": "Learning goal not found"}, 404
    if 'describe' in data or 'roi_tag' in data:
        return {"error": "Only the 'progress' field can be updated on this endpoint"}, 400
    if 'progress' in data:
        new_progress = data.get('progress')
        
        # Quick validation before sending to DB constraint
        if not isinstance(new_progress, int) or new_progress < 0 or new_progress > 100:
            return {"error": "Progress must be an integer between 0 and 100"}, 400
            
        goal.progress = new_progress
        
        # MANUALLY update timestamp ONLY because progress changed
        goal.last_worked = datetime.now(timezone.utc)
        
        db.session.commit()
        return {"status": "Progress and last_worked updated successfully"}, 200

    return {"message": "No changes made (progress field missing)"}, 200

@goals_bp.route('/api/goals/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_goal(id):
    curr_id = get_jwt_identity()
    goal = LearningGoal.query.filter_by(id=id, user_id=curr_id).first()

    if not goal:
        return {"error": "Learning goal not found"}, 404

    db.session.delete(goal)
    db.session.commit()

    return {"status": "Learning goal deleted successfully"}, 200

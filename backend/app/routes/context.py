from app.models import LearningGoal,CollegeTask,TaskStatus
from datetime import datetime,timedelta,timezone

def build_context(user_id):
    seven_days_from_now = datetime.now() + timedelta(days=7)
    tasks= CollegeTask.query.filter(
        CollegeTask.user_id == user_id,
        CollegeTask.status != TaskStatus.FINISHED,
        CollegeTask.deadline <= seven_days_from_now
        ).all()
    
    assignments=[]
    exam=[]
    learning=[]
    goals= LearningGoal.query.filter_by(user_id=user_id).all()
    
    now= datetime.now(timezone.utc)

    for g in goals:
        roi_str = g.roi_tag.value.lower() if hasattr(g.roi_tag,'value') else str(g.roi_tag).lower()
        progress= g.progress or 0

        if roi_str=='high': roi_points=3
        elif roi_str =='medium': roi_points=2
        else: roi_points=1

        if progress >= 75: progress_points=3
        elif 25<= progress <75: progress_points=2
        else: progress_points=1

        # Handle timezone safe comparison
        if g.last_worked:
            last_worked_aware = g.last_worked.replace(tzinfo=timezone.utc) if g.last_worked.tzinfo is None else g.last_worked
            days_since_worked = (now - last_worked_aware).days
        else:
            days_since_worked = 999

        if roi_str=='high' and days_since_worked>=14: urgency_points=3
        elif roi_str=='high'and days_since_worked<14: urgency_points=2
        elif roi_str=='low' and days_since_worked>=14:urgency_points=0
        else: urgency_points=1

        priority_score= roi_points+progress_points+urgency_points

        learning.append({
            "describe": g.describe,
            "progress": g.progress,
            "roi_tag": roi_str.upper(),
            "last_worked": g.last_worked.isoformat() if g.last_worked else None,
            "priority_score": priority_score
        })
    learning.sort(key=lambda x: x["priority_score"], reverse=True)

    for t in tasks:
        data={
                "task":t.task,
                "status":t.status,
                "deadline":t.deadline.isoformat(),
                "last_worked":t.last_worked.isoformat() if t.last_worked else None
            }
        t_type = t.type.value if hasattr(t.type, 'value') else t.type
        if t_type == 'assignment':
            assignments.append(data)
        else:
            exam.append(data)
        
    return {"collegeTasks":{"assignment":assignments,"exams":exam},"learning_goals":learning}


def format_context(data):
    assignment_list= data["collegeTasks"]["assignment"]
    exam_list= data["collegeTasks"]["exams"]
    goal_list= data.get("learning_goals",[])

    now= datetime.now(timezone.utc)
    lines = [f"Current date: {now.strftime('%d-%m-%Y')}\n", "COLLEGE TASKS"]

    # process assignments
    lines.append("Assignments: ")
    if not assignment_list:
        lines.append("  None due within 7 days.")
    for a in assignment_list:
        # Parse date and compute remaining days
        deadline_dt = datetime.fromisoformat(a["deadline"]).replace(tzinfo=timezone.utc)
        days_left = (deadline_dt.date() - now.date()).days
        lines.append(f"  - {a['task']}, Due in {days_left} days, Status: {a['status']}")
    
    # Process Exams
    lines.append("\nExams:")
    if not exam_list:
        lines.append("  None due within 7 days.")
    for e in exam_list:
        deadline_dt = datetime.fromisoformat(e["deadline"]).replace(tzinfo=timezone.utc)
        days_left = (deadline_dt.date() - now.date()).days
        lines.append(f"  - {e['task']}, Due in {days_left} days, Status: {e['status']}")
    
    
    # Process Goals
    lines.append("\n--- LEARNING GOALS ---")
    if not goal_list:
        lines.append("  No active goals listed.")
    for g in goal_list:
        if g["last_worked"]:
            last_worked_dt = datetime.fromisoformat(g["last_worked"]).replace(tzinfo=timezone.utc)
            days_ago = (now - last_worked_dt).days
            worked_str = f"{days_ago} days ago"
        else:
            worked_str = "Never"

        lines.append(f"  - [{g['roi_tag']}] {g['describe']} | Progress: {g['progress']}% | Last worked: {worked_str}")

    return "\n".join(lines)
    




    




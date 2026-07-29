from enum import Enum
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import Mapped,mapped_column
from datetime import datetime,timezone,date
from sqlalchemy import ForeignKey,Date,DateTime,CheckConstraint

db= SQLAlchemy()
class TaskType(str, Enum):
    EXAM="exam"
    ASSIGNMENT="assignment"
class TaskStatus(str, Enum):
    NOT_STARTED = "not started"
    ON_PROGRESS = "on progress"
    FINISHED = "finished"
class TaskROI(str,Enum):
    HIGH="high"
    MEDIUM="medium"
    LOW="low"

class User(db.Model):
    __tablename__= "users"
    id: Mapped[int]= mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(db.String(80), unique=True, nullable=False)
    created_at: Mapped[datetime]= mapped_column(default=lambda: datetime.now(timezone.utc))
    password: Mapped[str] = mapped_column(db.Text, nullable=False)

class CollegeTask(db.Model):
    __tablename__="college_tasks"
    taskId: Mapped[int]= mapped_column(primary_key=True)
    user_id: Mapped[int]= mapped_column(ForeignKey("users.id"),nullable=False)
    task: Mapped[str]= mapped_column(db.Text,nullable=False)
    type: Mapped[TaskType]= mapped_column(db.Enum(TaskType),nullable=False)
    status: Mapped[TaskStatus]= mapped_column(db.Enum(TaskStatus),nullable=False,default=TaskStatus.NOT_STARTED)
    deadline: Mapped[date]= mapped_column(Date, nullable=False)
    last_worked: Mapped[datetime]= mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    
class LearningGoal(db.Model):
    __tablename__="learning_goal"
    id: Mapped[int]= mapped_column(primary_key=True)
    user_id: Mapped[int]= mapped_column(ForeignKey("users.id"),nullable=False)
    describe: Mapped[str]= mapped_column(db.Text,nullable=False)
    progress: Mapped[int]= mapped_column(default=0,nullable=False)
    roi_tag: Mapped[TaskROI]= mapped_column(db.Enum(TaskROI),nullable=False)
    last_worked: Mapped[datetime]= mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )
    __table_args__=(
        CheckConstraint('progress>=0 AND progress<=100',name='check_percentage_range'),
    )

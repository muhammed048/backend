from flask_sqlalchemy import SQLAlchemy
from datetime import datetime,timezone
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import ForeignKey

db= SQLAlchemy()

class User(db.Model):
    __tablename__= "users"
    id: Mapped[int]= mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(db.String(80), unique=True, nullable=False)
    created_at: Mapped[datetime]= mapped_column(default=lambda: datetime.now(timezone.utc))
    password: Mapped[str] = mapped_column(db.Text, nullable=False)

class LogEntry(db.Model):
    __tablename__="log_entries"
    logId: Mapped[int]= mapped_column(primary_key=True)
    user_id: Mapped[int]= mapped_column(ForeignKey("users.id"),nullable=False)
    what_i_did: Mapped[str]= mapped_column(db.Text,nullable=False)
    what_i_struggled: Mapped[str]= mapped_column(db.Text)
    log_date: Mapped[datetime]= mapped_column(default=lambda: datetime.now(timezone.utc))
    created_at: Mapped[datetime]=mapped_column(default=lambda: datetime.now(timezone.utc))

class tag(db.Model):
    __tablename__="tags"
    id: Mapped[int]= mapped_column(primary_key=True)
    user_id: Mapped[int]= mapped_column(ForeignKey("users.id"),nullable=False)
    name: Mapped[str]=mapped_column(db.String(80), nullable=False)

class log_entry_tags(db.Model):
    __tablename__="log_entry_tags"
    log_id: Mapped[int]=mapped_column(ForeignKey("log_entries.logId"),nullable=False,primary_key=True)
    tag_id: Mapped[int]=mapped_column(ForeignKey("tags.id"),nullable=False,primary_key=True)
    

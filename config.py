from dotenv import load_dotenv
import os

load_dotenv(dotenv_path="a.env")

class Config:
    JWT_SECRET_KEY=os.getenv('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI=os.getenv('SQLALCHEMY_DATABASE_URI')
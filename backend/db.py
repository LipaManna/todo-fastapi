from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

load_dotenv()
DB_URL = os.getenv('DB_URL')

engine = create_engine(
    url= DB_URL,
    pool_size=20,
    max_overflow=5,
    pool_pre_ping=True
)

session = sessionmaker(
    bind=engine,
    autoflush=False
)

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()
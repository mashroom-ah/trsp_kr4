from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
#postgresql://user:pass@localhost/dbname
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:5432@localhost:5432/fapi"

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
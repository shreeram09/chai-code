import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Load environment variables from .env file
load_dotenv()

# Get configuration from environment variables
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///test.db")
DATABASE_ECHO = os.getenv("DATABASE_ECHO", "False").lower() == "true"

# Create engine with configurable echo setting
engine = create_engine(DATABASE_URL, echo=DATABASE_ECHO)
session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
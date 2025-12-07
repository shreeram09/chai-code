from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, Integer, String

Base = declarative_base()

class Tea(Base):
    __tablename__ = "tea_tbl"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    origin = Column(String)




from sqlalchemy import Column, Integer, String, Text
from app.core.database import Base

class Issue(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    repo = Column(String, index=True)
    github_id = Column(Integer, unique=True, index=True)
    title = Column(String)
    body = Column(Text, nullable=True)
    html_url = Column(String)
    created_at = Column(String)

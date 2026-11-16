from sqlalchemy import Column, Integer, String, Text
from backend.database.db import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String, default="OPEN")
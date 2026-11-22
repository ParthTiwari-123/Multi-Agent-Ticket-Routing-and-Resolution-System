
from sqlalchemy import Column, Integer, String, Text, Boolean

from backend.database.db import Base


class Ticket(Base):

    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(Integer, nullable=False)

    message = Column(Text, nullable=False)

    category = Column(String, nullable=True)

    priority = Column(String, nullable=True)

    assigned_department = Column(String, nullable=True)

    resolution = Column(Text, nullable=True)

    is_valid = Column(Boolean, nullable=True)

    validation_feedback = Column(Text, nullable=True)

    status = Column(String, default="OPEN")

    retry_count = Column(Integer, default=0)
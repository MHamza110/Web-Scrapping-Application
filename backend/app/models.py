from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, func
from .db import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False, index=True)
    url = Column(String, nullable=False)
    domain = Column(String, nullable=False)
    csv_filename = Column(String, nullable=False)
    count = Column(Integer, nullable=False)
    limit = Column(Integer, nullable=False)
    duration_seconds = Column(Float, nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)


class EcommerceProduct(Base):
    __tablename__ = "ecommerce_products"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    price = Column(String, nullable=True)
    availability = Column(String, nullable=True)
    rating = Column(String, nullable=True)
    url = Column(String, nullable=True)


class JobListing(Base):
    __tablename__ = "job_listings"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    company = Column(String, nullable=True)
    location = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    url = Column(String, nullable=True)
    posted = Column(String, nullable=True)


class Scholarship(Base):
    __tablename__ = "scholarships"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    title = Column(String, nullable=False)
    organization = Column(String, nullable=True)
    deadline = Column(String, nullable=True)
    eligibility = Column(String, nullable=True)
    amount = Column(String, nullable=True)
    description = Column(String, nullable=True)
    url = Column(String, nullable=True)
    country = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    posted_date = Column(String, nullable=True)

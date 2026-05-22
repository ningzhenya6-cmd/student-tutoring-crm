from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, date

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    display_name = db.Column(db.String(50), nullable=False, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False, default="")
    phone = db.Column(db.String(30), default="")
    wechat = db.Column(db.String(50), default="")
    country = db.Column(db.String(30), default="")
    school = db.Column(db.String(100), default="")
    grade = db.Column(db.String(30), default="")
    subjects = db.Column(db.String(200), default="")
    budget = db.Column(db.String(50), default="")
    source = db.Column(db.String(30), default="")
    stage = db.Column(db.String(30), default="咨询")
    notes = db.Column(db.Text, default="")
    intake_date = db.Column(db.Date, default=date.today)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    follow_ups = db.relationship("FollowUp", backref="customer", lazy="dynamic", order_by="FollowUp.created_at.desc()")
    conversions = db.relationship("Conversion", backref="customer", lazy="dynamic", order_by="Conversion.created_at.desc()")


class FollowUp(db.Model):
    __tablename__ = "follow_ups"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False)
    content = db.Column(db.Text, nullable=False, default="")
    follow_type = db.Column(db.String(20), default="沟通")
    next_follow_date = db.Column(db.Date, nullable=True)
    is_completed = db.Column(db.Boolean, default=False)
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Conversion(db.Model):
    __tablename__ = "conversions"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False)
    from_stage = db.Column(db.String(30), default="")
    to_stage = db.Column(db.String(30), nullable=False, default="咨询")
    notes = db.Column(db.Text, default="")
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

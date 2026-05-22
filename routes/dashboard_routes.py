from flask import Blueprint, render_template
from flask_login import login_required, current_user
from datetime import date
from models import db, Customer, FollowUp

dashboard_bp = Blueprint("dashboard", __name__)

STAGES = ["咨询", "需求分析", "试听", "跟单", "成交", "流失"]
SOURCES = ["抖音", "视频号", "小红书", "其他"]


@dashboard_bp.route("/")
@login_required
def index():
    user_id = current_user.id
    today = date.today()
    month_start = today.replace(day=1)

    total = Customer.query.filter_by(created_by=user_id).count()
    month_new = Customer.query.filter(
        Customer.created_by == user_id,
        Customer.created_at >= month_start,
    ).count()
    month_deals = Customer.query.filter(
        Customer.created_by == user_id,
        Customer.stage == "成交",
        Customer.updated_at >= month_start,
    ).count()

    source_data = []
    for s in SOURCES:
        cnt = Customer.query.filter_by(created_by=user_id, source=s).count()
        source_data.append({"name": s, "count": cnt})

    stage_data = []
    for s in STAGES:
        cnt = Customer.query.filter_by(created_by=user_id, stage=s).count()
        stage_data.append({"name": s, "count": cnt})

    upcoming = (
        db.session.query(Customer, FollowUp)
        .join(FollowUp, Customer.id == FollowUp.customer_id)
        .filter(
            Customer.created_by == user_id,
            FollowUp.next_follow_date <= today,
            FollowUp.is_completed == False,
        )
        .order_by(FollowUp.next_follow_date.asc())
        .limit(10)
        .all()
    )

    recent = (
        Customer.query.filter_by(created_by=user_id)
        .order_by(Customer.created_at.desc())
        .limit(8)
        .all()
    )

    return render_template(
        "dashboard.html",
        total=total,
        month_new=month_new,
        month_deals=month_deals,
        source_data=source_data,
        stage_data=stage_data,
        upcoming=upcoming,
        recent=recent,
    )

import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from datetime import date, datetime
from models import db, Customer, FollowUp, Conversion
from ai_service import extract_customer_info

customer_bp = Blueprint("customer", __name__)

SOURCES = ["抖音", "视频号", "小红书", "其他"]
STAGES = ["咨询", "需求分析", "试听", "跟单", "成交", "流失"]
FOLLOW_TYPES = ["沟通", "试听课", "报价", "其他"]


@customer_bp.route("/customers")
@login_required
def list_customers():
    user_id = current_user.id
    q = request.args.get("q", "").strip()
    source_filter = request.args.get("source", "").strip()
    stage_filter = request.args.get("stage", "").strip()
    page = request.args.get("page", 1, type=int)

    query = Customer.query.filter_by(created_by=user_id)
    if q:
        query = query.filter(
            Customer.name.contains(q)
            | Customer.phone.contains(q)
            | Customer.wechat.contains(q)
            | Customer.school.contains(q)
        )
    if source_filter:
        query = query.filter_by(source=source_filter)
    if stage_filter:
        query = query.filter_by(stage=stage_filter)

    customers = query.order_by(Customer.updated_at.desc()).paginate(page=page, per_page=20)

    return render_template(
        "customers.html",
        customers=customers,
        sources=SOURCES,
        stages=STAGES,
        current_q=q,
        current_source=source_filter,
        current_stage=stage_filter,
    )


@customer_bp.route("/customers/new", methods=["GET", "POST"])
@login_required
def new_customer():
    if request.method == "POST":
        c = Customer(
            name=request.form.get("name", "").strip(),
            phone=request.form.get("phone", "").strip(),
            wechat=request.form.get("wechat", "").strip(),
            country=request.form.get("country", "").strip(),
            school=request.form.get("school", "").strip(),
            grade=request.form.get("grade", "").strip(),
            subjects=request.form.get("subjects", "").strip(),
            budget=request.form.get("budget", "").strip(),
            source=request.form.get("source", ""),
            stage=request.form.get("stage", "咨询"),
            notes=request.form.get("notes", "").strip(),
            intake_date=parse_date(request.form.get("intake_date", "")),
            created_by=current_user.id,
        )
        db.session.add(c)
        db.session.commit()
        flash("客户添加成功")
        return redirect(url_for("customer.detail", customer_id=c.id))

    return render_template("customer_form.html", sources=SOURCES, stages=STAGES, customer=None, today=date.today())


@customer_bp.route("/customers/<int:customer_id>")
@login_required
def detail(customer_id):
    c = Customer.query.get_or_404(customer_id)
    if c.created_by != current_user.id:
        flash("无权访问")
        return redirect(url_for("customer.list_customers"))
    return render_template(
        "customer_detail.html",
        customer=c,
        sources=SOURCES,
        stages=STAGES,
        follow_types=FOLLOW_TYPES,
        today=date.today(),
    )


@customer_bp.route("/customers/<int:customer_id>", methods=["POST"])
@login_required
def edit_customer(customer_id):
    c = Customer.query.get_or_404(customer_id)
    if c.created_by != current_user.id:
        flash("无权访问")
        return redirect(url_for("customer.list_customers"))

    c.name = request.form.get("name", "").strip()
    c.phone = request.form.get("phone", "").strip()
    c.wechat = request.form.get("wechat", "").strip()
    c.country = request.form.get("country", "").strip()
    c.school = request.form.get("school", "").strip()
    c.grade = request.form.get("grade", "").strip()
    c.subjects = request.form.get("subjects", "").strip()
    c.budget = request.form.get("budget", "").strip()
    c.source = request.form.get("source", "")
    c.notes = request.form.get("notes", "").strip()
    c.intake_date = parse_date(request.form.get("intake_date", ""))
    c.updated_at = datetime.utcnow()
    db.session.commit()
    flash("客户信息已更新")
    return redirect(url_for("customer.detail", customer_id=c.id))


@customer_bp.route("/customers/<int:customer_id>/stage", methods=["POST"])
@login_required
def change_stage(customer_id):
    c = Customer.query.get_or_404(customer_id)
    if c.created_by != current_user.id:
        return "unauthorized", 403

    new_stage = request.form.get("stage", "").strip()
    if new_stage and new_stage != c.stage:
        conv = Conversion(
            customer_id=c.id,
            from_stage=c.stage,
            to_stage=new_stage,
            notes=request.form.get("notes", "").strip(),
            created_by=current_user.id,
        )
        c.stage = new_stage
        c.updated_at = datetime.utcnow()
        db.session.add(conv)
        db.session.commit()
        flash(f"阶段已更新：{conv.from_stage} → {conv.to_stage}")

    return redirect(url_for("customer.detail", customer_id=c.id))


@customer_bp.route("/customers/<int:customer_id>/follow-up", methods=["POST"])
@login_required
def add_follow_up(customer_id):
    c = Customer.query.get_or_404(customer_id)
    if c.created_by != current_user.id:
        return "unauthorized", 403

    fu = FollowUp(
        customer_id=c.id,
        content=request.form.get("content", "").strip(),
        follow_type=request.form.get("follow_type", "沟通"),
        next_follow_date=parse_date(request.form.get("next_follow_date", "")) or date.today(),
        created_by=current_user.id,
    )
    c.updated_at = datetime.utcnow()
    db.session.add(fu)
    db.session.commit()
    flash("跟进记录已添加")
    return redirect(url_for("customer.detail", customer_id=c.id))


@customer_bp.route("/customers/<int:customer_id>/follow-up/<int:fu_id>/toggle", methods=["POST"])
@login_required
def toggle_follow_up(customer_id, fu_id):
    c = Customer.query.get_or_404(customer_id)
    if c.created_by != current_user.id:
        return "unauthorized", 403
    fu = FollowUp.query.get_or_404(fu_id)
    fu.is_completed = not fu.is_completed
    db.session.commit()
    return redirect(url_for("customer.detail", customer_id=c.id))


@customer_bp.route("/api/ai/extract", methods=["POST"])
@login_required
def ai_extract():
    text = request.form.get("text", "").strip()
    if not text:
        return jsonify({"error": "请输入文本"}), 400
    try:
        result = extract_customer_info(text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": f"AI提取失败：{str(e)}"}), 500


def parse_date(s):
    if not s:
        return date.today()
    for fmt in ["%Y-%m-%d", "%Y/%m/%d", "%m-%d", "%m/%d"]:
        try:
            d = datetime.strptime(s, fmt).date()
            if d.year < 2000:
                d = d.replace(year=date.today().year)
            return d
        except ValueError:
            continue
    return date.today()

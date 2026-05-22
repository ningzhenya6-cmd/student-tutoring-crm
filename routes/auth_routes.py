from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user, remember=True)
            return redirect(url_for("dashboard.index"))
        flash("用户名或密码错误")
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        display_name = request.form.get("display_name", "").strip() or username
        if User.query.filter_by(username=username).first():
            flash("用户名已存在")
            return render_template("register.html")
        if len(password) < 4:
            flash("密码至少4位")
            return render_template("register.html")
        user = User(
            username=username,
            password_hash=generate_password_hash(password),
            display_name=display_name,
        )
        db.session.add(user)
        db.session.commit()
        login_user(user, remember=True)
        return redirect(url_for("dashboard.index"))
    return render_template("register.html")


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

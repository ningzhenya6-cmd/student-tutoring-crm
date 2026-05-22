import csv
import io
from datetime import date
from flask import Blueprint, render_template, Response, send_file
from flask_login import login_required, current_user
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from models import Customer, FollowUp

export_bp = Blueprint("export", __name__)

FIELDS = [
    ("name", "姓名"), ("phone", "手机号"), ("wechat", "微信号"),
    ("country", "留学国家"), ("school", "学校"), ("grade", "年级"),
    ("subjects", "科目"), ("budget", "预算"), ("source", "获客渠道"),
    ("stage", "当前阶段"), ("notes", "备注"), ("intake_date", "录入日期"),
    ("created_at", "创建时间"),
]


@export_bp.route("/export")
@login_required
def export_page():
    return render_template("export.html")


@export_bp.route("/export/csv")
@login_required
def export_csv():
    user_id = current_user.id
    customers = Customer.query.filter_by(created_by=user_id).order_by(Customer.updated_at.desc()).all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([f[1] for f in FIELDS])
    for c in customers:
        writer.writerow([getattr(c, f[0], "") for f in FIELDS])

    output.seek(0)
    return Response(
        output.getvalue().encode("utf-8-sig"),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename=crm_export_{date.today()}.csv"},
    )


@export_bp.route("/export/excel")
@login_required
def export_excel():
    user_id = current_user.id
    customers = Customer.query.filter_by(created_by=user_id).order_by(Customer.updated_at.desc()).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "客户数据"

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="0D6EFD", end_color="0D6EFD", fill_type="solid")
    header_align = Alignment(horizontal="center")

    for col, (_, label) in enumerate(FIELDS, 1):
        cell = ws.cell(row=1, column=col, value=label)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align

    for row, c in enumerate(customers, 2):
        for col, (field, _) in enumerate(FIELDS, 1):
            val = getattr(c, field, "")
            if isinstance(val, date):
                val = val.isoformat()
            elif hasattr(val, "isoformat"):
                val = val.isoformat()
            ws.cell(row=row, column=col, value=str(val) if val else "")

    for col in range(1, len(FIELDS) + 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 14

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return send_file(
        buf,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=f"crm_export_{date.today()}.xlsx",
    )

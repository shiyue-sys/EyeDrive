"""检测报告导出模块（PDF + Excel）"""
import os
import io
import tempfile
from datetime import datetime
from pathlib import Path

# matplotlib 配置（生成图表用）
import matplotlib
matplotlib.use("Agg")  # 无界面后端，避免与 Qt 冲突
import matplotlib.pyplot as plt
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
matplotlib.rcParams["axes.unicode_minus"] = False


# =====================================================================
# Excel 导出
# =====================================================================
def export_excel(sessions, user_info, output_path):
    """
    导出 Excel 报告。三个 sheet：
      - 概览：用户信息 + 总计统计
      - 会话明细：每次检测一行
      - 统计：按日期聚合
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()

    # 通用样式
    title_font = Font(name="微软雅黑", size=14, bold=True, color="FFFFFF")
    title_fill = PatternFill(start_color="1A73E8", end_color="1A73E8", fill_type="solid")
    header_font = Font(name="微软雅黑", size=11, bold=True)
    header_fill = PatternFill(start_color="F3F4F6", end_color="F3F4F6", fill_type="solid")
    cell_align = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style="thin", color="E5E7EB"),
        right=Side(style="thin", color="E5E7EB"),
        top=Side(style="thin", color="E5E7EB"),
        bottom=Side(style="thin", color="E5E7EB"),
    )

    # ---------- Sheet 1: 概览 ----------
    ws1 = wb.active
    ws1.title = "概览"

    # 大标题
    ws1.merge_cells("A1:D1")
    ws1["A1"] = "EyeDrive 驾驶员安全检测报告"
    ws1["A1"].font = title_font
    ws1["A1"].fill = title_fill
    ws1["A1"].alignment = cell_align
    ws1.row_dimensions[1].height = 32

    # 用户信息
    row = 3
    ws1.cell(row=row, column=1, value="用户信息").font = header_font
    ws1.cell(row=row, column=1).fill = header_fill
    ws1.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    row += 1
    info_rows = [
        ("用户名", user_info.get("username", "")),
        ("昵称", user_info.get("nickname", "")),
        ("角色", "管理员" if user_info.get("role") == "admin" else "普通用户"),
        ("报告生成时间", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        ("报告统计范围", f"{len(sessions)} 次检测会话"),
    ]
    for k, v in info_rows:
        ws1.cell(row=row, column=1, value=k).font = Font(bold=True)
        ws1.cell(row=row, column=2, value=str(v))
        ws1.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
        row += 1

    # 总计统计
    row += 1
    ws1.cell(row=row, column=1, value="总计统计").font = header_font
    ws1.cell(row=row, column=1).fill = header_fill
    ws1.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    row += 1

    totals = _calc_totals(sessions)
    stats_rows = [
        ("检测会话总数", totals["sessions"]),
        ("总检测时长（分钟）", totals["minutes"]),
        ("眨眼总次数", totals["blinks"]),
        ("哈欠总次数", totals["yawns"]),
        ("点头总次数", totals["nods"]),
        ("使用手机次数", totals["phone"]),
        ("喝水次数", totals["drink"]),
        ("吸烟次数", totals["smoke"]),
        ("出现疲劳的会话数", totals["fatigue_sessions"]),
    ]
    for k, v in stats_rows:
        ws1.cell(row=row, column=1, value=k).font = Font(bold=True)
        ws1.cell(row=row, column=2, value=v)
        row += 1

    ws1.column_dimensions["A"].width = 22
    ws1.column_dimensions["B"].width = 28
    ws1.column_dimensions["C"].width = 16
    ws1.column_dimensions["D"].width = 16

    # ---------- Sheet 2: 会话明细 ----------
    ws2 = wb.create_sheet("会话明细")
    headers = [
        "ID", "开始时间", "结束时间", "时长(秒)", "来源", "来源详情",
        "眨眼", "哈欠", "点头", "手机", "喝水", "吸烟", "平均FPS", "疲劳等级"
    ]
    for col, h in enumerate(headers, start=1):
        c = ws2.cell(row=1, column=col, value=h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = cell_align
        c.border = border

    for row_idx, s in enumerate(sessions, start=2):
        values = [
            s.get("id"),
            _fmt_dt(s.get("start_time")),
            _fmt_dt(s.get("end_time")),
            s.get("duration_seconds"),
            "摄像头" if s.get("video_source") == "camera" else "视频文件",
            s.get("source_detail") or "",
            s.get("total_blinks") or 0,
            s.get("total_yawns") or 0,
            s.get("total_nods") or 0,
            s.get("total_phone") or 0,
            s.get("total_drink") or 0,
            s.get("total_smoke") or 0,
            round(s.get("avg_fps") or 0, 2),
            s.get("fatigue_level") or "—",
        ]
        for col, v in enumerate(values, start=1):
            c = ws2.cell(row=row_idx, column=col, value=v)
            c.alignment = cell_align
            c.border = border

    # 自动列宽
    for col in range(1, len(headers) + 1):
        max_width = max(
            len(str(ws2.cell(row=r, column=col).value or "")) for r in range(1, ws2.max_row + 1)
        )
        ws2.column_dimensions[get_column_letter(col)].width = min(max(max_width + 4, 10), 30)

    # ---------- Sheet 3: 按日期统计 ----------
    ws3 = wb.create_sheet("按日期统计")
    date_headers = ["日期", "会话数", "眨眼", "哈欠", "点头", "手机", "喝水", "吸烟"]
    for col, h in enumerate(date_headers, start=1):
        c = ws3.cell(row=1, column=col, value=h)
        c.font = header_font
        c.fill = header_fill
        c.alignment = cell_align
        c.border = border

    by_date = _group_by_date(sessions)
    for row_idx, (d, vals) in enumerate(sorted(by_date.items()), start=2):
        ws3.cell(row=row_idx, column=1, value=d)
        ws3.cell(row=row_idx, column=2, value=vals["count"])
        ws3.cell(row=row_idx, column=3, value=vals["blinks"])
        ws3.cell(row=row_idx, column=4, value=vals["yawns"])
        ws3.cell(row=row_idx, column=5, value=vals["nods"])
        ws3.cell(row=row_idx, column=6, value=vals["phone"])
        ws3.cell(row=row_idx, column=7, value=vals["drink"])
        ws3.cell(row=row_idx, column=8, value=vals["smoke"])
        for col in range(1, 9):
            ws3.cell(row=row_idx, column=col).alignment = cell_align
            ws3.cell(row=row_idx, column=col).border = border
    for col in range(1, 9):
        ws3.column_dimensions[get_column_letter(col)].width = 14

    wb.save(output_path)
    return output_path


# =====================================================================
# PDF 导出
# =====================================================================
def export_pdf(sessions, user_info, output_path):
    """生成 PDF 报告。包括标题、用户信息、统计概览、图表、会话明细。"""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT

    # 注册中文字体
    chinese_font = _register_chinese_font(pdfmetrics, TTFont)

    # 生成图表临时文件
    chart_paths = []
    chart_paths.append(_make_summary_chart(sessions))
    chart_paths.append(_make_trend_chart(sessions))

    # PDF 文档
    doc = SimpleDocTemplate(
        output_path, pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title", parent=styles["Title"], fontName=chinese_font, fontSize=20,
        textColor=colors.HexColor("#1A73E8"), alignment=TA_CENTER, spaceAfter=20,
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"], fontName=chinese_font, fontSize=14,
        textColor=colors.HexColor("#1F2937"), spaceBefore=14, spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"], fontName=chinese_font, fontSize=10.5,
        textColor=colors.HexColor("#374151"), leading=16,
    )
    small_style = ParagraphStyle(
        "Small", parent=styles["Normal"], fontName=chinese_font, fontSize=9,
        textColor=colors.HexColor("#6B7280"), alignment=TA_CENTER,
    )

    story = []
    story.append(Paragraph("EyeDrive 驾驶员安全检测报告", title_style))
    story.append(Paragraph(
        f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", small_style))
    story.append(Spacer(1, 0.6 * cm))

    # 用户信息
    story.append(Paragraph("一、用户信息", h2_style))
    user_data = [
        ["用户名", user_info.get("username", "—")],
        ["昵称", user_info.get("nickname", "—")],
        ["角色", "管理员" if user_info.get("role") == "admin" else "普通用户"],
        ["统计范围", f"{len(sessions)} 次检测会话"],
    ]
    user_table = Table(user_data, colWidths=[4 * cm, 12 * cm])
    user_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), chinese_font),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F3F4F6")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#374151")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E5E7EB")),
    ]))
    story.append(user_table)

    # 统计概览
    story.append(Paragraph("二、统计概览", h2_style))
    totals = _calc_totals(sessions)
    stats_data = [
        ["检测会话总数", str(totals["sessions"])],
        ["总检测时长（分钟）", str(totals["minutes"])],
        ["眨眼总次数", str(totals["blinks"])],
        ["哈欠总次数", str(totals["yawns"])],
        ["点头总次数", str(totals["nods"])],
        ["使用手机次数", str(totals["phone"])],
        ["喝水次数", str(totals["drink"])],
        ["吸烟次数", str(totals["smoke"])],
        ["出现疲劳的会话数", str(totals["fatigue_sessions"])],
    ]
    stats_table = Table(stats_data, colWidths=[6 * cm, 10 * cm])
    stats_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), chinese_font),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#F3F4F6")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E5E7EB")),
    ]))
    story.append(stats_table)

    # 图表
    story.append(Paragraph("三、统计图表", h2_style))
    for path in chart_paths:
        if path and os.path.exists(path):
            img = Image(path, width=16 * cm, height=10 * cm)
            story.append(img)
            story.append(Spacer(1, 0.4 * cm))

    # 会话明细（如果太多，只展示最近 30 条）
    story.append(PageBreak())
    story.append(Paragraph("四、会话明细", h2_style))
    show_sessions = sessions[:30]
    if len(sessions) > 30:
        story.append(Paragraph(
            f"（共 {len(sessions)} 次会话，仅展示最近 30 次。完整数据请查看 Excel 报告）",
            small_style))
        story.append(Spacer(1, 0.2 * cm))

    if show_sessions:
        table_header = [
            "ID", "开始时间", "时长(秒)", "眨眼", "哈欠", "点头",
            "手机", "喝水", "吸烟", "疲劳"
        ]
        table_data = [table_header]
        for s in show_sessions:
            table_data.append([
                str(s.get("id", "")),
                _fmt_dt(s.get("start_time"))[:16] if s.get("start_time") else "—",
                str(s.get("duration_seconds") or 0),
                str(s.get("total_blinks") or 0),
                str(s.get("total_yawns") or 0),
                str(s.get("total_nods") or 0),
                str(s.get("total_phone") or 0),
                str(s.get("total_drink") or 0),
                str(s.get("total_smoke") or 0),
                s.get("fatigue_level") or "—",
            ])
        sess_table = Table(table_data, repeatRows=1)
        sess_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), chinese_font),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1A73E8")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E5E7EB")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F9FAFB")]),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(sess_table)
    else:
        story.append(Paragraph("（暂无检测会话数据）", body_style))

    # Footer
    story.append(Spacer(1, 1 * cm))
    story.append(Paragraph("—— 报告结束 ——", small_style))
    story.append(Paragraph("本报告由 EyeDrive 驾驶员安全检测系统自动生成", small_style))

    doc.build(story)

    # 清理临时图片
    for path in chart_paths:
        try:
            os.unlink(path)
        except Exception:
            pass

    return output_path


# =====================================================================
# 辅助函数
# =====================================================================
def _calc_totals(sessions):
    fatigue_sessions = sum(1 for s in sessions if s.get("fatigue_level") == "疲劳")
    minutes = round(sum(s.get("duration_seconds") or 0 for s in sessions) / 60, 1)
    return {
        "sessions": len(sessions),
        "minutes": minutes,
        "blinks": sum(s.get("total_blinks") or 0 for s in sessions),
        "yawns": sum(s.get("total_yawns") or 0 for s in sessions),
        "nods": sum(s.get("total_nods") or 0 for s in sessions),
        "phone": sum(s.get("total_phone") or 0 for s in sessions),
        "drink": sum(s.get("total_drink") or 0 for s in sessions),
        "smoke": sum(s.get("total_smoke") or 0 for s in sessions),
        "fatigue_sessions": fatigue_sessions,
    }


def _group_by_date(sessions):
    out = {}
    for s in sessions:
        dt = s.get("start_time")
        if not dt:
            continue
        d = dt.strftime("%Y-%m-%d") if hasattr(dt, "strftime") else str(dt)[:10]
        e = out.setdefault(d, dict(count=0, blinks=0, yawns=0, nods=0,
                                   phone=0, drink=0, smoke=0))
        e["count"] += 1
        e["blinks"] += s.get("total_blinks") or 0
        e["yawns"] += s.get("total_yawns") or 0
        e["nods"] += s.get("total_nods") or 0
        e["phone"] += s.get("total_phone") or 0
        e["drink"] += s.get("total_drink") or 0
        e["smoke"] += s.get("total_smoke") or 0
    return out


def _fmt_dt(dt):
    if not dt:
        return ""
    if isinstance(dt, str):
        return dt
    try:
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return str(dt)


def _make_summary_chart(sessions):
    """生成总览饼图（疲劳指标 vs 分心指标占比）"""
    if not sessions:
        return None
    totals = _calc_totals(sessions)
    fatigue_total = totals["blinks"] + totals["yawns"] * 5 + totals["nods"] * 5
    distract_total = totals["phone"] + totals["drink"] + totals["smoke"]
    if fatigue_total == 0 and distract_total == 0:
        return None

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))

    # 左：疲劳指标
    fatigue_labels = ["眨眼", "哈欠", "点头"]
    fatigue_values = [totals["blinks"], totals["yawns"], totals["nods"]]
    axes[0].pie(fatigue_values, labels=fatigue_labels, autopct="%1.1f%%",
                colors=["#0EA5E9", "#F59E0B", "#EF4444"])
    axes[0].set_title("疲劳指标分布", fontsize=12, fontweight="bold")

    # 右：分心指标
    distract_labels = ["手机", "喝水", "吸烟"]
    distract_values = [totals["phone"], totals["drink"], totals["smoke"]]
    if sum(distract_values) > 0:
        axes[1].pie(distract_values, labels=distract_labels, autopct="%1.1f%%",
                    colors=["#8B5CF6", "#10B981", "#DC2626"])
        axes[1].set_title("分心行为分布", fontsize=12, fontweight="bold")
    else:
        axes[1].text(0.5, 0.5, "未检测到分心行为", ha="center", va="center",
                     fontsize=14, color="#9CA3AF", transform=axes[1].transAxes)
        axes[1].axis("off")

    plt.tight_layout()
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    f.close()
    plt.savefig(f.name, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return f.name


def _make_trend_chart(sessions):
    """生成按日期的趋势图"""
    by_date = _group_by_date(sessions)
    if not by_date:
        return None

    days = sorted(by_date.keys())
    blinks = [by_date[d]["blinks"] for d in days]
    yawns = [by_date[d]["yawns"] for d in days]
    nods = [by_date[d]["nods"] for d in days]

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(days, blinks, "o-", label="眨眼", color="#0EA5E9", linewidth=2)
    ax.plot(days, yawns, "s-", label="哈欠", color="#F59E0B", linewidth=2)
    ax.plot(days, nods, "^-", label="点头", color="#EF4444", linewidth=2)
    ax.set_title("疲劳指标趋势", fontsize=12, fontweight="bold")
    ax.set_xlabel("日期")
    ax.set_ylabel("次数")
    ax.legend(loc="upper left")
    ax.grid(True, linestyle="--", alpha=0.4)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    f.close()
    plt.savefig(f.name, dpi=120, bbox_inches="tight")
    plt.close(fig)
    return f.name


def _register_chinese_font(pdfmetrics, TTFont):
    """注册系统中文字体到 reportlab，返回字体名"""
    candidates = [
        ("MicrosoftYaHei", r"C:\Windows\Fonts\msyh.ttc"),
        ("MicrosoftYaHei", r"C:\Windows\Fonts\msyh.ttf"),
        ("SimHei", r"C:\Windows\Fonts\simhei.ttf"),
        ("SimSun", r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for name, path in candidates:
        if os.path.exists(path):
            try:
                pdfmetrics.registerFont(TTFont(name, path))
                return name
            except Exception:
                continue
    return "Helvetica"  # fallback (中文会变方框，但程序不会崩)

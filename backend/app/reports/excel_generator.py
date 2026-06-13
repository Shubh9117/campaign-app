"""
Excel Generator — openpyxl-based Excel report generation for AccrediFlow.

Generates multi-sheet Excel workbooks for campaign summaries and
PO attainment NBA SAR-format tables with conditional formatting.
"""
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

import structlog
from bson import ObjectId

from app.core.config import settings

logger = structlog.get_logger()

_REPORTS_DIR = Path(settings.UPLOAD_DIR) / "reports"

# ── Color palette ──────────────────────────────────────────────────────────────
COLOR_NAVY = "1F3864"
COLOR_NAVY_LIGHT = "2F5496"
COLOR_WHITE = "FFFFFF"
COLOR_LIGHT_BLUE = "D9E1F2"
COLOR_GREEN = "C6EFCE"
COLOR_GREEN_FONT = "276221"
COLOR_RED = "FFC7CE"
COLOR_RED_FONT = "9C0006"
COLOR_YELLOW = "FFEB9C"
COLOR_YELLOW_FONT = "9C6500"
COLOR_HEADER_TEXT = "FFFFFF"
COLOR_GREY = "F2F2F2"
COLOR_BORDER = "BFBFBF"


def _ensure_reports_dir() -> Path:
    _REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    return _REPORTS_DIR


def _get_openpyxl_styles():
    """Import and return openpyxl style components."""
    try:
        from openpyxl.styles import (  # type: ignore
            Alignment,
            Border,
            Font,
            PatternFill,
            Side,
        )
        return Alignment, Border, Font, PatternFill, Side
    except ImportError as exc:
        raise RuntimeError(
            "openpyxl is not installed. Install it with: pip install openpyxl"
        ) from exc


def _make_header_fill(color: str = COLOR_NAVY):
    from openpyxl.styles import PatternFill  # type: ignore
    return PatternFill(start_color=color, end_color=color, fill_type="solid")


def _make_font(bold: bool = False, color: str = "000000", size: int = 10):
    from openpyxl.styles import Font  # type: ignore
    return Font(bold=bold, color=color, size=size)


def _make_alignment(horizontal: str = "left", vertical: str = "center", wrap: bool = False):
    from openpyxl.styles import Alignment  # type: ignore
    return Alignment(horizontal=horizontal, vertical=vertical, wrap_text=wrap)


def _make_thin_border():
    from openpyxl.styles import Border, Side  # type: ignore
    thin = Side(style="thin", color=COLOR_BORDER)
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def _apply_header_style(cell, color: str = COLOR_NAVY, font_size: int = 10):
    cell.fill = _make_header_fill(color)
    cell.font = _make_font(bold=True, color=COLOR_WHITE, size=font_size)
    cell.alignment = _make_alignment(horizontal="center", vertical="center", wrap=True)
    cell.border = _make_thin_border()


def _apply_cell_style(cell, bold: bool = False, fill_color: Optional[str] = None,
                      font_color: str = "000000", align: str = "left", wrap: bool = True,
                      font_size: int = 10):
    cell.font = _make_font(bold=bold, color=font_color, size=font_size)
    cell.alignment = _make_alignment(horizontal=align, vertical="center", wrap=wrap)
    cell.border = _make_thin_border()
    if fill_color:
        cell.fill = _make_header_fill(fill_color)


# ── Campaign Excel ─────────────────────────────────────────────────────────────

async def generate_campaign_excel(campaign_id: str) -> Path:
    """
    Generate a multi-sheet Excel workbook for a campaign.

    Sheet 1: Campaign Summary (stats, response rate, metadata)
    Sheet 2: Raw Responses (one row per response, one column per question)
    Sheet 3: CO/PO Attainment (if applicable)

    Returns:
        Path to the generated .xlsx file.
    """
    try:
        import openpyxl  # type: ignore
        from openpyxl import Workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is not installed.") from exc

    from app.models.feedback_campaign import FeedbackCampaign
    from app.models.feedback_response import FeedbackResponse
    from app.models.feedback_token import FeedbackToken, TokenStatus

    campaign = await FeedbackCampaign.get(ObjectId(campaign_id))
    if not campaign:
        raise ValueError(f"Campaign {campaign_id} not found")

    responses = await FeedbackResponse.find(
        {"campaign_id": campaign_id}
    ).sort([("submitted_at", -1)]).to_list()

    wb = Workbook()

    # ── Sheet 1: Campaign Summary ──────────────────────────────────────────────
    ws_summary = wb.active
    ws_summary.title = "Campaign Summary"
    _write_campaign_summary_sheet(ws_summary, campaign, responses)

    # ── Sheet 2: Raw Responses ─────────────────────────────────────────────────
    ws_responses = wb.create_sheet("Raw Responses")
    _write_raw_responses_sheet(ws_responses, campaign, responses)

    # ── Sheet 3: CO/PO Attainment ──────────────────────────────────────────────
    ws_attainment = wb.create_sheet("CO-PO Attainment")
    await _write_attainment_sheet(ws_attainment, campaign)

    # Save file
    _ensure_reports_dir()
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"campaign_{campaign_id}_{timestamp}.xlsx"
    file_path = _REPORTS_DIR / filename
    wb.save(str(file_path))

    logger.info(
        "campaign_excel_generated",
        campaign_id=campaign_id,
        path=str(file_path),
    )
    return file_path


def _write_campaign_summary_sheet(ws, campaign, responses: list) -> None:
    """Write Campaign Summary sheet."""
    from openpyxl.utils import get_column_letter

    # Title row
    ws.merge_cells("A1:D1")
    title_cell = ws["A1"]
    title_cell.value = f"Campaign Summary Report — {campaign.title}"
    title_cell.fill = _make_header_fill(COLOR_NAVY)
    title_cell.font = _make_font(bold=True, color=COLOR_WHITE, size=13)
    title_cell.alignment = _make_alignment(horizontal="center")
    ws.row_dimensions[1].height = 28

    # Metadata rows
    metadata = [
        ("Campaign Title", campaign.title),
        ("Feedback Type", campaign.feedback_type.replace("_", " ").title()),
        ("Academic Year", campaign.academic_year),
        ("Semester", str(campaign.semester) if campaign.semester else "—"),
        ("Status", campaign.status.value.upper()),
        ("Created At", campaign.created_at.strftime("%d %B %Y")),
        ("Start Date", campaign.actual_start.strftime("%d %B %Y") if campaign.actual_start else "—"),
        ("Close Date", campaign.actual_close.strftime("%d %B %Y") if campaign.actual_close else "—"),
    ]

    row = 3
    for key, val in metadata:
        ws[f"A{row}"] = key
        ws[f"B{row}"] = val
        _apply_cell_style(ws[f"A{row}"], bold=True, fill_color=COLOR_LIGHT_BLUE)
        _apply_cell_style(ws[f"B{row}"])
        row += 1

    row += 1
    # Stats header
    ws.merge_cells(f"A{row}:D{row}")
    ws[f"A{row}"] = "Response Statistics"
    _apply_header_style(ws[f"A{row}"], color=COLOR_NAVY_LIGHT, font_size=11)
    ws.row_dimensions[row].height = 22
    row += 1

    stats_headers = ["Metric", "Value"]
    for col_idx, h in enumerate(stats_headers, 1):
        cell = ws.cell(row=row, column=col_idx, value=h)
        _apply_header_style(cell)
    row += 1

    total_invited = campaign.stats.get("total_invited", 0)
    total_responses = len(responses)
    response_rate = round(total_responses / total_invited * 100, 2) if total_invited > 0 else 0.0

    submitted_responses = [r for r in responses if r.status.value == "complete"]
    partial_responses = [r for r in responses if r.status.value == "partial"]
    avg_time = (
        round(sum(r.completion_time_seconds or 0 for r in submitted_responses) / len(submitted_responses))
        if submitted_responses
        else 0
    )

    stats_rows = [
        ("Total Invited", total_invited),
        ("Total Responses", total_responses),
        ("Complete Responses", len(submitted_responses)),
        ("Partial Responses", len(partial_responses)),
        ("Response Rate (%)", f"{response_rate:.2f}%"),
        ("Avg Completion Time (sec)", avg_time),
    ]

    for key, val in stats_rows:
        ws.cell(row=row, column=1, value=key)
        ws.cell(row=row, column=2, value=val)
        _apply_cell_style(ws.cell(row=row, column=1), bold=True)
        _apply_cell_style(ws.cell(row=row, column=2), align="center")
        row += 1

    # Column widths
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 25
    ws.column_dimensions["C"].width = 20
    ws.column_dimensions["D"].width = 20

    ws.cell(row=row + 1, column=1, value=f"Generated: {datetime.utcnow().strftime('%d %B %Y %H:%M UTC')}")
    ws.cell(row=row + 1, column=1).font = _make_font(size=9, color="808080")


def _write_raw_responses_sheet(ws, campaign, responses: list) -> None:
    """Write Raw Responses sheet with one row per response, one col per question."""
    # Build question list from resolved sections
    questions = []
    for section in campaign.resolved_sections:
        for q in section.get("questions", []):
            questions.append({
                "question_id": q.get("question_id"),
                "text": q.get("text", "")[:80],
                "type": q.get("type", ""),
            })

    if not questions and not responses:
        ws["A1"] = "No responses available."
        return

    # Header row
    fixed_cols = ["Response #", "Respondent Type", "Submitted At", "Completion Time (s)", "Status"]
    all_headers = fixed_cols + [q["text"] for q in questions]

    for col_idx, header in enumerate(all_headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        _apply_header_style(cell)
    ws.row_dimensions[1].height = 40

    # Data rows
    for row_idx, response in enumerate(responses, 2):
        answer_map = {a.get("question_id"): a.get("value") for a in response.answers}

        ws.cell(row=row_idx, column=1, value=row_idx - 1)
        ws.cell(row=row_idx, column=2, value=response.respondent_type)
        ws.cell(row=row_idx, column=3, value=response.submitted_at.strftime("%d/%m/%Y %H:%M"))
        ws.cell(row=row_idx, column=4, value=response.completion_time_seconds or "—")
        ws.cell(row=row_idx, column=5, value=response.status.value)

        fill_color = COLOR_GREY if row_idx % 2 == 0 else None

        for col_offset, q in enumerate(questions):
            col_num = len(fixed_cols) + col_offset + 1
            val = answer_map.get(q["question_id"], "—")
            if isinstance(val, list):
                val = "; ".join(str(v) for v in val)
            elif val is None:
                val = "—"
            cell = ws.cell(row=row_idx, column=col_num, value=val)
            _apply_cell_style(cell, fill_color=fill_color, font_size=9)

        for c in range(1, 6):
            _apply_cell_style(ws.cell(row=row_idx, column=c), fill_color=fill_color, font_size=9)

    # Auto-fit column widths (approximate)
    for col_idx in range(1, len(all_headers) + 1):
        from openpyxl.utils import get_column_letter
        col_letter = get_column_letter(col_idx)
        if col_idx <= len(fixed_cols):
            ws.column_dimensions[col_letter].width = 20
        else:
            ws.column_dimensions[col_letter].width = 25

    # Freeze top row
    ws.freeze_panes = "A2"


async def _write_attainment_sheet(ws, campaign) -> None:
    """Write CO/PO Attainment sheet if the campaign has attainment data."""
    from app.models.attainment_record import AttainmentRecord, AttainmentType

    ws["A1"] = "CO / PO Attainment Data"
    _apply_header_style(ws["A1"], color=COLOR_NAVY_LIGHT, font_size=12)
    ws.merge_cells("A1:G1")
    ws.row_dimensions[1].height = 24

    has_data = False

    # CO Attainment
    if campaign.subject_id:
        record = await AttainmentRecord.find_one(
            {
                "subject_id": campaign.subject_id,
                "academic_year": campaign.academic_year,
                "attainment_type": AttainmentType.CO,
            }
        )
        if record and record.co_attainments:
            has_data = True
            headers = ["CO Code", "Description", "Avg Score (1-5)", "Attainment %", "Target %", "Gap %", "Status"]
            row = 3
            ws.cell(row=row, column=1, value="Course Outcome Attainment")
            ws.merge_cells(f"A{row}:G{row}")
            _apply_header_style(ws.cell(row=row, column=1), color=COLOR_NAVY_LIGHT)
            row += 1

            for col_idx, h in enumerate(headers, 1):
                _apply_header_style(ws.cell(row=row, column=col_idx))
                ws.cell(row=row, column=col_idx).value = h
            row += 1

            for co in record.co_attainments:
                att_pct = co.get("attainment_percentage", 0.0)
                target_pct = co.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
                gap = round(target_pct - att_pct, 2)
                status = "Attained" if att_pct >= target_pct else "Not Attained"

                row_data = [
                    co.get("co_code", ""),
                    co.get("description", ""),
                    round(co.get("avg_score", 0.0), 2),
                    round(att_pct, 2),
                    round(target_pct, 2),
                    gap,
                    status,
                ]
                for col_idx, val in enumerate(row_data, 1):
                    cell = ws.cell(row=row, column=col_idx, value=val)
                    if col_idx == 4:  # Attainment %
                        fill = COLOR_GREEN if att_pct >= target_pct else COLOR_RED
                        font_color = COLOR_GREEN_FONT if att_pct >= target_pct else COLOR_RED_FONT
                        _apply_cell_style(cell, fill_color=fill, font_color=font_color, align="center", bold=True)
                    elif col_idx == 7:  # Status
                        fill = COLOR_GREEN if status == "Attained" else COLOR_RED
                        font_color = COLOR_GREEN_FONT if status == "Attained" else COLOR_RED_FONT
                        _apply_cell_style(cell, fill_color=fill, font_color=font_color, align="center", bold=True)
                    else:
                        _apply_cell_style(cell, align="center" if col_idx >= 3 else "left")
                row += 1

    # PO Attainment
    if campaign.program_id:
        record = await AttainmentRecord.find_one(
            {
                "program_id": campaign.program_id,
                "academic_year": campaign.academic_year,
                "attainment_type": AttainmentType.PO,
            }
        )
        if record and record.po_attainments:
            has_data = True
            row = (ws.max_row or 1) + 2
            ws.cell(row=row, column=1, value="Program Outcome Attainment")
            ws.merge_cells(f"A{row}:G{row}")
            _apply_header_style(ws.cell(row=row, column=1), color=COLOR_NAVY_LIGHT)
            row += 1

            po_headers = ["PO Code", "Title", "Direct %", "Indirect %", "Final %", "Target %", "Status"]
            for col_idx, h in enumerate(po_headers, 1):
                _apply_header_style(ws.cell(row=row, column=col_idx))
                ws.cell(row=row, column=col_idx).value = h
            row += 1

            for po in record.po_attainments:
                final = po.get("attainment_percentage", 0.0)
                target = po.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
                status = "Attained" if final >= target else "Not Attained"

                row_data = [
                    po.get("po_code", ""),
                    po.get("title", ""),
                    round(po.get("direct_attainment", 0.0), 2),
                    round(po.get("indirect_attainment", 0.0), 2),
                    round(final, 2),
                    round(target, 2),
                    status,
                ]
                for col_idx, val in enumerate(row_data, 1):
                    cell = ws.cell(row=row, column=col_idx, value=val)
                    if col_idx == 5:  # Final %
                        fill = COLOR_GREEN if final >= target else COLOR_RED
                        font_color = COLOR_GREEN_FONT if final >= target else COLOR_RED_FONT
                        _apply_cell_style(cell, fill_color=fill, font_color=font_color, align="center", bold=True)
                    elif col_idx == 7:  # Status
                        fill = COLOR_GREEN if status == "Attained" else COLOR_RED
                        font_color = COLOR_GREEN_FONT if status == "Attained" else COLOR_RED_FONT
                        _apply_cell_style(cell, fill_color=fill, font_color=font_color, align="center", bold=True)
                    else:
                        _apply_cell_style(cell, align="center" if col_idx >= 3 else "left")
                row += 1

    if not has_data:
        ws["A3"] = "No attainment data available for this campaign."
        _apply_cell_style(ws["A3"])

    # Column widths
    col_widths = [12, 40, 15, 15, 15, 12, 14]
    from openpyxl.utils import get_column_letter
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ── PO Attainment Excel (NBA SAR format) ──────────────────────────────────────

async def generate_po_attainment_excel(
    program_id: str,
    academic_year: str,
) -> Path:
    """
    Generate PO Attainment Excel in NBA SAR table format.

    - Header rows styled in dark navy blue
    - Attainment % with conditional formatting (red < 60, green >= 60)
    - Target column included
    - Direct/Indirect breakdown

    Returns:
        Path to the generated .xlsx file.
    """
    try:
        from openpyxl import Workbook
    except ImportError as exc:
        raise RuntimeError("openpyxl is not installed.") from exc

    from app.models.program import Program
    from app.models.program_outcome import ProgramOutcome
    from app.services.analytics_service import get_po_attainment_analytics

    program = await Program.get(ObjectId(program_id))
    if not program:
        raise ValueError(f"Program {program_id} not found")

    po_analytics = await get_po_attainment_analytics(program_id, academic_year)
    po_data = po_analytics.get("po_data", [])

    wb = Workbook()
    ws = wb.active
    ws.title = "PO Attainment"

    # ── Title block ────────────────────────────────────────────────────────────
    ws.merge_cells("A1:I1")
    title = ws["A1"]
    title.value = f"Program Outcome Attainment — NBA SAR Format"
    title.fill = _make_header_fill(COLOR_NAVY)
    title.font = _make_font(bold=True, color=COLOR_WHITE, size=14)
    title.alignment = _make_alignment(horizontal="center")
    ws.row_dimensions[1].height = 30

    ws.merge_cells("A2:I2")
    subtitle = ws["A2"]
    subtitle.value = f"Program: {program.name} ({program.code}) | Academic Year: {academic_year}"
    subtitle.fill = _make_header_fill(COLOR_NAVY_LIGHT)
    subtitle.font = _make_font(bold=True, color=COLOR_WHITE, size=11)
    subtitle.alignment = _make_alignment(horizontal="center")
    ws.row_dimensions[2].height = 22

    # ── Summary stats row ──────────────────────────────────────────────────────
    attained = sum(1 for p in po_data if p["status"] == "attained")
    total = len(po_data)
    avg_att = po_analytics.get("avg_po_attainment", 0.0)

    ws.merge_cells("A3:I3")
    summary = ws["A3"]
    summary.value = (
        f"Total POs: {total}  |  Attained: {attained}  |  Not Attained: {total - attained}"
        f"  |  Avg Attainment: {avg_att:.2f}%"
        f"  |  Direct Weight: {po_analytics.get('direct_weight', 0.8)*100:.0f}%"
        f"  |  Indirect Weight: {po_analytics.get('indirect_weight', 0.2)*100:.0f}%"
    )
    summary.fill = _make_header_fill(COLOR_LIGHT_BLUE)
    summary.font = _make_font(bold=True, color=COLOR_NAVY, size=10)
    summary.alignment = _make_alignment(horizontal="center")
    ws.row_dimensions[3].height = 20

    # ── Column headers ─────────────────────────────────────────────────────────
    headers = [
        "PO Code", "PO Number", "PO Title",
        "Direct Attainment (%)", "Indirect Attainment (%)",
        "Final Attainment (%)", "Target (%)",
        "Gap (%)", "Compliance Status",
    ]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col_idx, value=h)
        _apply_header_style(cell, color=COLOR_NAVY, font_size=10)
    ws.row_dimensions[4].height = 35

    # ── PO data rows ───────────────────────────────────────────────────────────
    for row_idx, po in enumerate(po_data, 5):
        final = po.get("final_attainment", 0.0)
        target = po.get("target_percentage", settings.DEFAULT_TARGET_PERCENTAGE)
        gap = po.get("gap", round(target - final, 2))
        attained_flag = final >= target

        row_fill = None if row_idx % 2 != 0 else COLOR_GREY

        row_data = [
            po.get("po_code", ""),
            po.get("po_number", ""),
            po.get("title", ""),
            round(po.get("direct_attainment", 0.0), 2),
            round(po.get("indirect_attainment", 0.0), 2),
            round(final, 2),
            round(target, 2),
            round(abs(gap), 2) if not attained_flag else 0.0,
            "Attained" if attained_flag else "Not Attained",
        ]

        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)

            if col_idx == 6:  # Final Attainment %
                fill = COLOR_GREEN if attained_flag else COLOR_RED
                font_color = COLOR_GREEN_FONT if attained_flag else COLOR_RED_FONT
                _apply_cell_style(cell, fill_color=fill, font_color=font_color,
                                  bold=True, align="center")
            elif col_idx == 8:  # Gap
                fill = COLOR_GREEN if attained_flag else (COLOR_YELLOW if gap < 15 else COLOR_RED)
                _apply_cell_style(cell, fill_color=fill, align="center")
            elif col_idx == 9:  # Status
                fill = COLOR_GREEN if attained_flag else COLOR_RED
                font_color = COLOR_GREEN_FONT if attained_flag else COLOR_RED_FONT
                _apply_cell_style(cell, fill_color=fill, font_color=font_color,
                                  bold=True, align="center")
            elif col_idx in (4, 5, 7):
                _apply_cell_style(cell, align="center", fill_color=row_fill)
            else:
                _apply_cell_style(cell, fill_color=row_fill,
                                  align="center" if col_idx == 2 else "left")

    # ── Legend ─────────────────────────────────────────────────────────────────
    legend_row = len(po_data) + 7
    ws.cell(row=legend_row, column=1, value="Legend:").font = _make_font(bold=True, size=9)
    ws.cell(row=legend_row, column=2, value="Attained (≥ Target)").fill = _make_header_fill(COLOR_GREEN)
    ws.cell(row=legend_row, column=2).font = _make_font(color=COLOR_GREEN_FONT, size=9)
    ws.cell(row=legend_row, column=3, value="Not Attained (< Target)").fill = _make_header_fill(COLOR_RED)
    ws.cell(row=legend_row, column=3).font = _make_font(color=COLOR_RED_FONT, size=9)
    ws.cell(row=legend_row, column=4, value="Minor Gap (< 15%)").fill = _make_header_fill(COLOR_YELLOW)
    ws.cell(row=legend_row, column=4).font = _make_font(color=COLOR_YELLOW_FONT, size=9)

    ws.cell(row=legend_row + 1, column=1, value=f"Generated: {datetime.utcnow().strftime('%d %B %Y %H:%M UTC')}")
    ws.cell(row=legend_row + 1, column=1).font = _make_font(size=9, color="808080")

    # ── Column widths ──────────────────────────────────────────────────────────
    col_widths = [12, 12, 40, 22, 22, 22, 14, 12, 18]
    from openpyxl.utils import get_column_letter
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    ws.freeze_panes = "A5"

    # Add a second sheet: NBA SAR Summary
    ws2 = wb.create_sheet("NBA SAR Summary")
    _write_nba_sar_summary_sheet(ws2, program, po_data, academic_year, po_analytics)

    # Save
    _ensure_reports_dir()
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"po_attainment_{program_id}_{academic_year}_{timestamp}.xlsx"
    file_path = _REPORTS_DIR / filename
    wb.save(str(file_path))

    logger.info(
        "po_attainment_excel_generated",
        program_id=program_id,
        academic_year=academic_year,
        path=str(file_path),
    )
    return file_path


def _write_nba_sar_summary_sheet(ws, program, po_data: list, academic_year: str, analytics: dict) -> None:
    """Write a concise NBA SAR summary sheet."""
    ws.merge_cells("A1:F1")
    ws["A1"].value = "NBA SAR — Criterion 3: Program Outcomes Summary"
    ws["A1"].fill = _make_header_fill(COLOR_NAVY)
    ws["A1"].font = _make_font(bold=True, color=COLOR_WHITE, size=12)
    ws["A1"].alignment = _make_alignment(horizontal="center")
    ws.row_dimensions[1].height = 28

    ws.merge_cells("A2:F2")
    ws["A2"].value = f"{program.name} ({program.code}) — {academic_year}"
    ws["A2"].fill = _make_header_fill(COLOR_NAVY_LIGHT)
    ws["A2"].font = _make_font(bold=True, color=COLOR_WHITE, size=10)
    ws["A2"].alignment = _make_alignment(horizontal="center")

    # NBA compliance table
    headers = ["NBA Criterion", "Parameter", "Value", "Threshold", "Status", "Remarks"]
    for col_idx, h in enumerate(headers, 1):
        _apply_header_style(ws.cell(row=4, column=col_idx))
        ws.cell(row=4, column=col_idx).value = h
    ws.row_dimensions[4].height = 30

    total = len(po_data)
    attained = sum(1 for p in po_data if p["status"] == "attained")
    avg = analytics.get("avg_po_attainment", 0.0)
    compliance_rate = round(attained / total * 100, 2) if total > 0 else 0.0

    sar_rows = [
        ("Criterion 3.1", "Total POs Defined", total, "≥ 12 (NBA Standard)", "—", ""),
        ("Criterion 3.2", "POs Attained (≥ Target)", attained, f"≥ {round(total * 0.6)}", "—", ""),
        ("Criterion 3.3", "PO Compliance Rate (%)", f"{compliance_rate:.2f}%", "≥ 60%",
         "Compliant" if compliance_rate >= 60 else "Non-Compliant", ""),
        ("Criterion 3.4", "Average PO Attainment (%)", f"{avg:.2f}%", "≥ 60%",
         "Compliant" if avg >= 60 else "Non-Compliant", ""),
        ("Criterion 3.5", "Direct Attainment Weight", f"{analytics.get('direct_weight', 0.8) * 100:.0f}%",
         "80% (Recommended)", "—", ""),
        ("Criterion 3.6", "Indirect Attainment Weight", f"{analytics.get('indirect_weight', 0.2) * 100:.0f}%",
         "20% (Recommended)", "—", ""),
    ]

    for row_idx, (criterion, param, value, threshold, status, remarks) in enumerate(sar_rows, 5):
        row_data = [criterion, param, value, threshold, status, remarks]
        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=val)
            if col_idx == 5 and status == "Compliant":
                _apply_cell_style(cell, fill_color=COLOR_GREEN, font_color=COLOR_GREEN_FONT, bold=True, align="center")
            elif col_idx == 5 and status == "Non-Compliant":
                _apply_cell_style(cell, fill_color=COLOR_RED, font_color=COLOR_RED_FONT, bold=True, align="center")
            else:
                _apply_cell_style(cell, fill_color=COLOR_GREY if row_idx % 2 == 0 else None)

    from openpyxl.utils import get_column_letter
    col_widths = [16, 35, 22, 22, 18, 30]
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

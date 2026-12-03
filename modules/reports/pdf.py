"""Build PDF reports for imported user data with ReportLab."""
from __future__ import annotations

import io
from datetime import date
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.charts.legends import Legend
from reportlab.graphics.shapes import Drawing, String
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config.theme import COLORWAY, DARK_GREEN, GREEN, LIGHT_GRAY, WATER_BLUE, WHITE
from modules.analysis.importer import CleanReport
from modules.i18n import t

PDF_LANGUAGES = ("fr", "en")


def _safe(text: object) -> str:
    """Escape mini-HTML and replace characters unavailable in the PDF's CP1252 font."""
    escaped = escape("" if text is None else str(text))
    return escaped.encode("cp1252", "replace").decode("cp1252")


def _hex_color(index: int):
    """Convert a themed color to a ReportLab color."""
    source = COLORWAY[index % len(COLORWAY)]
    return HexColor(source)


def _number(value: object) -> str:
    """Format a finite number with two decimals, or a missing value as a dash."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "-"
    if pd.isna(number):
        return "-"
    return f"{number:.2f}"


def build_import_report(
    lang: str,
    filename: str,
    data: pd.DataFrame,
    report: CleanReport,
    summary: pd.DataFrame,
    percent: bool,
    generated_on: date | None = None,
) -> bytes:
    """Build an imported-data PDF report and return its bytes."""
    if lang not in PDF_LANGUAGES:
        raise ValueError("PDF reports are available only in French or English")

    output = io.BytesIO()
    document = SimpleDocTemplate(output, pagesize=A4, rightMargin=1.8 * cm, leftMargin=1.8 * cm,
                                 topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    story = []

    header = Table(
        [
            [
                Image("static/images/logo_symbole.png", width=2 * cm, height=2 * cm),
                Paragraph(_safe(t("pdf_title", lang)), styles["Title"]),
            ]
        ],
        colWidths=[2.4 * cm, 14 * cm],
    )
    header.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.extend([header, Spacer(1, 0.35 * cm)])

    generated = generated_on or date.today()
    story.append(Paragraph(_safe(t("pdf_file", lang, name=filename)), styles["Normal"]))
    story.append(Paragraph(_safe(t("pdf_generated", lang, date=generated.isoformat())), styles["Normal"]))
    story.append(Spacer(1, 0.45 * cm))

    story.append(Paragraph(_safe(t("report_title", lang)), styles["Heading2"]))
    cleaning_rows = [
        [_safe(t("report_in", lang)), str(report.observations_in)],
        [_safe(t("report_out", lang)), str(report.observations_out)],
    ]
    cleaning_messages = (
        ("dropped_missing_year", "report_dropped_year"),
        ("dropped_missing_value", "report_dropped_value"),
        ("dropped_out_of_range", "report_dropped_range"),
        ("merged_duplicates", "report_merged"),
    )
    for attribute, key in cleaning_messages:
        count = getattr(report, attribute)
        if count > 0:
            cleaning_rows.append([_safe(t(key, lang, n=count)), ""])
    cleaning_table = Table(cleaning_rows, colWidths=[13.5 * cm, 2.5 * cm])
    cleaning_table.setStyle(TableStyle([
        ("TEXTCOLOR", (0, 0), (-1, -1), HexColor(DARK_GREEN)),
        ("GRID", (0, 0), (-1, -1), 0.25, HexColor(LIGHT_GRAY)),
        ("BACKGROUND", (0, 0), (-1, 1), HexColor(LIGHT_GRAY)),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
    ]))
    story.extend([cleaning_table, Spacer(1, 0.45 * cm)])

    story.append(Paragraph(_safe(t("summary_title", lang)), styles["Heading2"]))
    columns = ["group", "indicator", "points", "first_value", "last_value", "change", "slope_per_year"]
    summary_rows = [[_safe(t(f"col_{column}", lang)) for column in columns]]
    for row in summary.itertuples(index=False):
        summary_rows.append([
            _safe(getattr(row, "group")),
            _safe(getattr(row, "indicator")),
            str(int(getattr(row, "points"))) if not pd.isna(getattr(row, "points")) else "-",
            _number(getattr(row, "first_value")),
            _number(getattr(row, "last_value")),
            _number(getattr(row, "change")),
            _number(getattr(row, "slope_per_year")),
        ])
    summary_table = Table(summary_rows, repeatRows=1)
    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor(DARK_GREEN)),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor(WHITE)),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor(WHITE), HexColor(LIGHT_GRAY)]),
        ("GRID", (0, 0), (-1, -1), 0.25, HexColor(LIGHT_GRAY)),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.extend([summary_table, Spacer(1, 0.45 * cm)])

    truncated_message = {
        "fr": "Seuls les 6 premiers groupes sont traces dans ce graphique.",
        "en": "Only the first 6 groups are plotted in this chart.",
    }
    for indicator in sorted(data["indicator"].dropna().unique(), key=lambda value: str(value)):
        indicator_data = data[data["indicator"] == indicator]
        story.append(Paragraph(_safe(indicator), styles["Heading2"]))
        groups = sorted(indicator_data["group"].dropna().unique(), key=lambda value: str(value))
        plotted_groups = groups[:6]
        drawing = Drawing(500, 220)
        line_plot = LinePlot()
        line_plot.x = 55
        line_plot.y = 35
        line_plot.height = 155
        line_plot.width = 390
        line_plot.xValueAxis.visible = True
        line_plot.yValueAxis.visible = True
        if percent:
            line_plot.yValueAxis.valueMin = 0
            line_plot.yValueAxis.valueMax = 100
        else:
            line_plot.yValueAxis.valueMin = None
            line_plot.yValueAxis.valueMax = None

        series = []
        plotted_points = []
        for index, group in enumerate(plotted_groups):
            part = indicator_data[indicator_data["group"] == group].sort_values("year")
            if part.empty:
                continue
            points = [(float(year), float(value)) for year, value in zip(part["year"], part["value"])
                      if pd.notna(year) and pd.notna(value)]
            if not points:
                continue
            plotted_points.append(points)
            series.append((str(group), index))
        if plotted_points:
            line_plot.data = plotted_points

        drawing.add(line_plot)
        if series:
            legend = Legend()
            legend.x = 55
            legend.y = 205
            legend.columnMaximum = 3
            legend.deltax = 120
            legend.deltay = 12
            legend.fontName = "Helvetica"
            legend.fontSize = 7
            legend.colorNamePairs = [
                (_hex_color(index), _safe(group))
                for group, index in series
            ]
            drawing.add(legend)
        drawing.add(String(55, 12, _safe(t("year_label", lang)), fontName="Helvetica", fontSize=7,
                           fillColor=HexColor(DARK_GREEN)))
        if percent:
            drawing.add(String(8, 110, _safe(t("unit_percent_label", lang)), fontName="Helvetica", fontSize=7,
                               fillColor=HexColor(DARK_GREEN), angle=90))
        story.extend([drawing, Spacer(1, 0.2 * cm)])
        if len(groups) > 6:
            story.append(Paragraph(_safe(truncated_message[lang]), styles["Normal"]))

    story.append(Spacer(1, 0.35 * cm))
    story.append(Paragraph(_safe(t("pdf_method_title", lang)), styles["Heading2"]))
    story.append(Paragraph(_safe(t("pdf_method_text", lang)), styles["Normal"]))
    story.append(Paragraph(_safe(t("summary_note", lang)), styles["Normal"]))

    def add_footer(canvas, page_document) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(HexColor(DARK_GREEN))
        canvas.drawString(document.leftMargin, 0.7 * cm, "SMART ENVIRONMENT CHAD")
        canvas.drawRightString(A4[0] - document.rightMargin, 0.7 * cm,
                               _safe(t("pdf_page", lang, n=canvas.getPageNumber())))
        canvas.restoreState()

    document.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    return output.getvalue()

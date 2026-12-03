"""Build PDF reports for imported user data with ReportLab."""
from __future__ import annotations

import io
import math
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from reportlab.graphics.charts.legends import Legend
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from config.theme import COLORWAY, DARK_GREEN, LIGHT_GRAY, WHITE
from modules.analysis.importer import CleanReport
from modules.i18n import t

PDF_LANGUAGES = ("fr", "en")
MAX_SERIES = 6
ROOT = Path(__file__).resolve().parent.parent.parent
LOGO_PATH = ROOT / "static" / "images" / "logo_symbole.png"


def _plain(text: object) -> str:
    """Make text drawable with the standard PDF font (cp1252). No escaping: for table cells, canvas and chart strings."""
    return ("" if text is None else str(text)).encode("cp1252", "replace").decode("cp1252")


def _safe(text: object) -> str:
    """Escape mini-HTML for Paragraph, then make the text drawable with the standard PDF font."""
    return _plain(escape("" if text is None else str(text)))


def _hex_color(index: int):
    """Convert a themed color to a ReportLab color."""
    return HexColor(COLORWAY[index % len(COLORWAY)])


def _number(value: object) -> str:
    """Format a finite number with two decimals, or a missing value as a dash."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "-"
    if pd.isna(number):
        return "-"
    return f"{number:.2f}"


def _chart_series(indicator_data: pd.DataFrame) -> list[tuple[str, list[tuple[float, float]]]]:
    """Return (group, points) pairs for the first MAX_SERIES groups, alphabetically, skipping groups without points."""
    series: list[tuple[str, list[tuple[float, float]]]] = []
    for group in sorted(indicator_data["group"].dropna().unique(), key=str)[:MAX_SERIES]:
        part = indicator_data[indicator_data["group"] == group].sort_values("year")
        points = [
            (float(year), float(value))
            for year, value in zip(part["year"], part["value"])
            if pd.notna(year) and pd.notna(value)
        ]
        if points:
            series.append((str(group), points))
    return series


def _header_section(
    lang: str,
    filename: str,
    generated_on: date | None,
    styles,
) -> list:
    """Return title and document metadata flowables."""
    header = Table(
        [[
            Image(str(LOGO_PATH), width=2 * cm, height=2 * cm),
            Paragraph(_safe(t("pdf_title", lang)), styles["Title"]),
        ]],
        colWidths=[2.4 * cm, 14 * cm],
    )
    header.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    generated = generated_on or date.today()
    return [
        header,
        Spacer(1, 0.35 * cm),
        Paragraph(_safe(t("pdf_file", lang, name=filename)), styles["Normal"]),
        Paragraph(_safe(t("pdf_generated", lang, date=generated.isoformat())), styles["Normal"]),
        Spacer(1, 0.45 * cm),
    ]


def _cleaning_section(lang: str, report: CleanReport, styles) -> list:
    """Return cleaning report flowables."""
    cell_style = ParagraphStyle(
        "cell",
        parent=styles["Normal"],
        fontSize=7,
        leading=9,
    )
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
            cleaning_rows.append([
                Paragraph(_safe(t(key, lang, n=count)), cell_style),
                str(count),
            ])

    cleaning_table = Table(cleaning_rows, colWidths=[14.4 * cm, 3.0 * cm])
    cleaning_table.setStyle(TableStyle([
        ("TEXTCOLOR", (0, 0), (-1, -1), HexColor(DARK_GREEN)),
        ("GRID", (0, 0), (-1, -1), 0.25, HexColor(LIGHT_GRAY)),
        ("BACKGROUND", (0, 0), (-1, 1), HexColor(LIGHT_GRAY)),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
    ]))
    return [
        Paragraph(_safe(t("report_title", lang)), styles["Heading2"]),
        cleaning_table,
        Spacer(1, 0.45 * cm),
    ]


def _summary_section(lang: str, summary: pd.DataFrame, styles) -> list:
    """Return summary table flowables."""
    cell_style = ParagraphStyle(
        "cell",
        parent=styles["Normal"],
        fontSize=7,
        leading=9,
    )
    columns = ["group", "indicator", "points", "first_value", "last_value", "change", "slope_per_year"]
    summary_rows = [[_plain(t(f"col_{column}", lang)) for column in columns]]
    for row in summary.itertuples(index=False):
        summary_rows.append([
            Paragraph(_safe(getattr(row, "group")), cell_style),
            Paragraph(_safe(getattr(row, "indicator")), cell_style),
            str(int(getattr(row, "points"))) if not pd.isna(getattr(row, "points")) else "-",
            _number(getattr(row, "first_value")),
            _number(getattr(row, "last_value")),
            _number(getattr(row, "change")),
            _number(getattr(row, "slope_per_year")),
        ])
    summary_table = Table(
        summary_rows,
        repeatRows=1,
        colWidths=[3.6 * cm, 4.4 * cm, 1.6 * cm, 2.0 * cm, 2.0 * cm, 1.9 * cm, 1.9 * cm],
    )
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
    return [
        Paragraph(_safe(t("summary_title", lang)), styles["Heading2"]),
        summary_table,
        Spacer(1, 0.45 * cm),
    ]


def _chart_sections(lang: str, data: pd.DataFrame, percent: bool, styles) -> list:
    """Return chart flowables, with one drawing per indicator."""
    flowables = []
    truncated_message = {
        "fr": "Seuls les 6 premiers groupes sont tracés dans ce graphique.",
        "en": "Only the first 6 groups are plotted in this chart.",
    }
    for indicator in sorted(data["indicator"].dropna().unique(), key=lambda value: str(value)):
        indicator_data = data[data["indicator"] == indicator]
        title = Paragraph(_safe(indicator), styles["Heading2"])
        series = _chart_series(indicator_data)
        plotted_points = [points for _, points in series]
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
        if plotted_points:
            years = sorted({x for points in plotted_points for x, _ in points})
            if years:
                first_year, last_year = min(years), max(years)
                if first_year == last_year:
                    last_year = first_year + 1
                line_plot.xValueAxis.valueMin = first_year
                line_plot.xValueAxis.valueMax = last_year
                line_plot.xValueAxis.valueStep = max(1, math.ceil((last_year - first_year) / 10))
                line_plot.xValueAxis.labelTextFormat = "%d"
            line_plot.data = plotted_points
            for position, (_, _) in enumerate(series):
                color = _hex_color(position)
                line_plot.lines[position].strokeColor = color
                line_plot.lines[position].strokeWidth = 1.5
                marker = makeMarker("FilledCircle")
                marker.fillColor = color
                marker.strokeColor = color
                line_plot.lines[position].symbol = marker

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
                (_hex_color(position), _plain(group))
                for position, (group, _) in enumerate(series)
            ]
            drawing.add(legend)
        drawing.add(String(
            55,
            12,
            _plain(t("year_label", lang)),
            fontName="Helvetica",
            fontSize=7,
            fillColor=HexColor(DARK_GREEN),
        ))
        if percent:
            drawing.add(String(
                8,
                110,
                _plain(t("unit_percent_label", lang)),
                fontName="Helvetica",
                fontSize=7,
                fillColor=HexColor(DARK_GREEN),
                angle=90,
            ))
        chart_flowables = [title, drawing]
        if indicator_data["group"].nunique() > MAX_SERIES:
            chart_flowables.append(Paragraph(_safe(truncated_message[lang]), styles["Normal"]))
        flowables.append(KeepTogether(chart_flowables))
        flowables.append(Spacer(1, 0.2 * cm))
    return flowables


def _method_section(lang: str, styles) -> list:
    """Return method and limitation flowables."""
    return [
        Spacer(1, 0.35 * cm),
        Paragraph(_safe(t("pdf_method_title", lang)), styles["Heading2"]),
        Paragraph(_safe(t("pdf_method_text", lang)), styles["Normal"]),
        Paragraph(_safe(t("summary_note", lang)), styles["Normal"]),
    ]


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
    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )
    styles = getSampleStyleSheet()
    story = []
    story.extend(_header_section(lang, filename, generated_on, styles))
    story.extend(_cleaning_section(lang, report, styles))
    story.extend(_summary_section(lang, summary, styles))
    story.extend(_chart_sections(lang, data, percent, styles))
    story.extend(_method_section(lang, styles))

    def add_footer(canvas, page_document) -> None:
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(HexColor(DARK_GREEN))
        canvas.drawString(document.leftMargin, 0.7 * cm, "SMART ENVIRONMENT CHAD")
        canvas.drawRightString(
            A4[0] - document.rightMargin,
            0.7 * cm,
            _plain(t("pdf_page", lang, n=canvas.getPageNumber())),
        )
        canvas.restoreState()

    document.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    return output.getvalue()

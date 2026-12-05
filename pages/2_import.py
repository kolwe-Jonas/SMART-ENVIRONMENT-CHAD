"""User file import, cleaning and summary indicators."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from config.theme import COLORWAY
from modules.analysis import importer
from modules.i18n import SUPPORTED_LANGUAGES, t
from modules.reports import pdf
from modules.ui.charts import PLOT_CONFIG, style_figure
from modules.ui.images import set_background, show
from modules.ui.layout import setup_page
from modules.ui.auth import require_login
from modules.ui.loading import loading

lang = setup_page("import_title")
set_background("bg_accueil")
show("logo_symbole", width=100)
st.title(t("import_title", lang))
require_login(lang)
st.write(t("import_intro", lang))
st.caption(t("privacy_note", lang))

uploaded = st.file_uploader(
    t("upload_label", lang),
    type=["csv", "xlsx", "json"],
    help=t("upload_help", lang),
)
if uploaded is None:
    st.info(t("upload_prompt", lang))
    st.stop()

try:
    table = importer.read_table(uploaded.getvalue(), uploaded.name)
except importer.ImportDataError as error:
    st.error(t(f"import_error_{error.code}", lang))
    st.stop()

st.subheader(t("preview_title", lang))
st.dataframe(table.head(10), width="stretch")

st.subheader(t("mapping_title", lang))
year_candidates = [
    column
    for column in table.columns
    if any(token in column.lower() for token in ("year", "annee", "année", "date"))
]
year_default = year_candidates[0] if year_candidates else table.columns[0]
year_column = st.selectbox(
    t("year_column_label", lang),
    options=list(table.columns),
    index=list(table.columns).index(year_default),
)

value_options = [column for column in table.columns if column != year_column]
numeric_values = importer.numeric_like_columns(table, exclude=[year_column])
numeric_values = [column for column in numeric_values if column in value_options]
value_columns = st.multiselect(
    t("value_columns_label", lang),
    options=value_options,
    default=numeric_values,
)

group_column = st.selectbox(
    t("group_column_label", lang),
    options=[None, *list(table.columns)],
    format_func=lambda column: t("group_none", lang) if column is None else str(column),
)
percent = st.checkbox(t("percent_checkbox", lang), value=True)

if not value_columns:
    st.info(t("need_columns", lang))
    st.stop()

try:
    result = importer.clean_table(
        table,
        year_column,
        value_columns,
        group_column,
        percent,
    )
except importer.ImportDataError as error:
    st.error(t(f"import_error_{error.code}", lang))
    st.stop()

if result.data.empty:
    st.warning(t("no_rows_left", lang))
    st.stop()

st.subheader(t("report_title", lang))
report_columns = st.columns(2)
report_columns[0].metric(t("report_in", lang), result.report.observations_in)
report_columns[1].metric(t("report_out", lang), result.report.observations_out)
report_messages = (
    ("dropped_missing_year", "report_dropped_year"),
    ("dropped_missing_value", "report_dropped_value"),
    ("dropped_out_of_range", "report_dropped_range"),
    ("merged_duplicates", "report_merged"),
)
for attribute, message_key in report_messages:
    count = getattr(result.report, attribute)
    if count > 0:
        st.caption(t(message_key, lang, n=count))

data = result.data.copy()
if group_column is None:
    data["group"] = t("group_all", lang)

st.subheader(t("summary_title", lang))
summary = importer.summarize(data)
summary = summary.rename(columns={column: t(f"col_{column}", lang) for column in summary.columns})
numeric_columns = summary.select_dtypes(include="number").columns
summary[numeric_columns] = summary[numeric_columns].round(2)
st.dataframe(summary, hide_index=True, width="stretch")
st.caption(t("summary_note", lang))

for indicator, indicator_data in data.groupby("indicator", sort=True):
    st.subheader(str(indicator))
    figure = px.line(
        indicator_data,
        x="year",
        y="value",
        color="group",
        markers=True,
        template="sec",
        color_discrete_sequence=COLORWAY,
    )
    figure.update_xaxes(title_text=t("year_label", lang))
    if percent:
        figure.update_yaxes(title_text=t("unit_percent_label", lang))
    else:
        figure.update_yaxes(title_text=str(indicator))
    figure = style_figure(figure, lang, percent=percent)
    st.plotly_chart(figure, width="stretch", config=PLOT_CONFIG)

st.download_button(
    t("download_clean", lang),
    data=importer.neutralize_formulas(data).to_csv(index=False).encode("utf-8-sig"),
    file_name="clean_data.csv",
    mime="text/csv",
)

st.caption(t("pdf_language_note", lang))
pdf_language_index = list(pdf.PDF_LANGUAGES).index(lang) if lang in pdf.PDF_LANGUAGES else 0
pdf_language = st.selectbox(
    t("pdf_language_label", lang),
    options=list(pdf.PDF_LANGUAGES),
    index=pdf_language_index,
    format_func=SUPPORTED_LANGUAGES.get,
)

pdf_data = result.data.copy()
if group_column is None:
    pdf_data["group"] = t("group_all", pdf_language)
pdf_summary = importer.summarize(pdf_data)


@st.cache_data(show_spinner=False)
def _pdf_bytes(
    pdf_language: str,
    filename: str,
    data: pd.DataFrame,
    report: importer.CleanReport,
    summary: pd.DataFrame,
    percent: bool,
) -> bytes:
    """Build the PDF report in memory."""
    return pdf.build_import_report(
        pdf_language,
        filename,
        data,
        report,
        summary,
        percent,
    )


with loading(t("pdf_building", lang)):
    pdf_bytes = _pdf_bytes(
        pdf_language,
        uploaded.name,
        pdf_data,
        result.report,
        pdf_summary,
        percent,
    )

st.download_button(
    t("download_pdf", lang),
    data=pdf_bytes,
    file_name="report.pdf",
    mime="application/pdf",
)

# Architecture

## Import graph

```mermaid
flowchart LR
    subgraph g_config["config"]
        n_config___init___py["config/__init__.py"]
        n_config_theme_py["config/theme.py"]
    end
    subgraph g_modules["modules"]
        n_modules___init___py["modules/__init__.py"]
    end
    subgraph g_modules_analysis["modules/analysis"]
        n_modules_analysis___init___py["modules/analysis/__init__.py"]
        n_modules_analysis_bootstrap_py["modules/analysis/bootstrap.py"]
        n_modules_analysis_catalog_py["modules/analysis/catalog.py"]
        n_modules_analysis_dataset_py["modules/analysis/dataset.py"]
        n_modules_analysis_forecast_py["modules/analysis/forecast.py"]
        n_modules_analysis_importer_py["modules/analysis/importer.py"]
        n_modules_analysis_indicators_py["modules/analysis/indicators.py"]
        n_modules_analysis_quality_py["modules/analysis/quality.py"]
    end
    subgraph g_modules_i18n["modules/i18n"]
        n_modules_i18n___init___py["modules/i18n/__init__.py"]
    end
    subgraph g_modules_reports["modules/reports"]
        n_modules_reports___init___py["modules/reports/__init__.py"]
        n_modules_reports_pdf_py["modules/reports/pdf.py"]
    end
    subgraph g_modules_services["modules/services"]
        n_modules_services___init___py["modules/services/__init__.py"]
        n_modules_services_sdg_py["modules/services/sdg.py"]
        n_modules_services_storage_py["modules/services/storage.py"]
        n_modules_services_worldbank_py["modules/services/worldbank.py"]
    end
    subgraph g_modules_ui["modules/ui"]
        n_modules_ui___init___py["modules/ui/__init__.py"]
        n_modules_ui_auth_py["modules/ui/auth.py"]
        n_modules_ui_charts_py["modules/ui/charts.py"]
        n_modules_ui_data_py["modules/ui/data.py"]
        n_modules_ui_images_py["modules/ui/images.py"]
        n_modules_ui_layout_py["modules/ui/layout.py"]
        n_modules_ui_loading_py["modules/ui/loading.py"]
        n_modules_ui_style_py["modules/ui/style.py"]
    end
    subgraph g_pages["pages"]
        n_pages_0_home_py["pages/0_home.py"]
        n_pages_1_dashboard_py["pages/1_dashboard.py"]
        n_pages_2_import_py["pages/2_import.py"]
    end
    subgraph g_root["root"]
        n_app_py["app.py"]
    end
    n_app_py --> n_modules_i18n___init___py
    n_modules_analysis_bootstrap_py --> n_modules_analysis_dataset_py
    n_modules_analysis_bootstrap_py --> n_modules_services_sdg_py
    n_modules_analysis_bootstrap_py --> n_modules_services_storage_py
    n_modules_analysis_bootstrap_py --> n_modules_services_worldbank_py
    n_modules_reports_pdf_py --> n_config_theme_py
    n_modules_reports_pdf_py --> n_modules_analysis_importer_py
    n_modules_reports_pdf_py --> n_modules_i18n___init___py
    n_modules_ui_auth_py --> n_modules_i18n___init___py
    n_modules_ui_charts_py --> n_config_theme_py
    n_modules_ui_charts_py --> n_modules_i18n___init___py
    n_modules_ui_data_py --> n_modules_analysis_bootstrap_py
    n_modules_ui_data_py --> n_modules_analysis_dataset_py
    n_modules_ui_data_py --> n_modules_i18n___init___py
    n_modules_ui_data_py --> n_modules_services_sdg_py
    n_modules_ui_data_py --> n_modules_services_storage_py
    n_modules_ui_data_py --> n_modules_services_worldbank_py
    n_modules_ui_data_py --> n_modules_ui_loading_py
    n_modules_ui_images_py --> n_config_theme_py
    n_modules_ui_layout_py --> n_modules_i18n___init___py
    n_modules_ui_layout_py --> n_modules_ui_auth_py
    n_modules_ui_layout_py --> n_modules_ui_style_py
    n_modules_ui_style_py --> n_config_theme_py
    n_pages_0_home_py --> n_modules_analysis_catalog_py
    n_pages_0_home_py --> n_modules_analysis_indicators_py
    n_pages_0_home_py --> n_modules_i18n___init___py
    n_pages_0_home_py --> n_modules_ui_data_py
    n_pages_0_home_py --> n_modules_ui_images_py
    n_pages_0_home_py --> n_modules_ui_layout_py
    n_pages_1_dashboard_py --> n_config_theme_py
    n_pages_1_dashboard_py --> n_modules_analysis_catalog_py
    n_pages_1_dashboard_py --> n_modules_analysis_forecast_py
    n_pages_1_dashboard_py --> n_modules_i18n___init___py
    n_pages_1_dashboard_py --> n_modules_ui_charts_py
    n_pages_1_dashboard_py --> n_modules_ui_data_py
    n_pages_1_dashboard_py --> n_modules_ui_images_py
    n_pages_1_dashboard_py --> n_modules_ui_layout_py
    n_pages_1_dashboard_py --> n_modules_ui_style_py
    n_pages_2_import_py --> n_config_theme_py
    n_pages_2_import_py --> n_modules_analysis_importer_py
    n_pages_2_import_py --> n_modules_i18n___init___py
    n_pages_2_import_py --> n_modules_reports_pdf_py
    n_pages_2_import_py --> n_modules_ui_auth_py
    n_pages_2_import_py --> n_modules_ui_charts_py
    n_pages_2_import_py --> n_modules_ui_images_py
    n_pages_2_import_py --> n_modules_ui_layout_py
    n_pages_2_import_py --> n_modules_ui_loading_py
```

## Modules and first docstring line

| Module | First docstring line |
|---|---|
| `app.py` | Streamlit navigation router. |
| `config/__init__.py` | (none) |
| `config/theme.py` | (none) |
| `modules/__init__.py` | (none) |
| `modules/analysis/__init__.py` | Analysis-layer package. |
| `modules/analysis/bootstrap.py` | Build the dataset on first use when the SQLite database is missing. |
| `modules/analysis/catalog.py` | Catalog of themes and indicators shown in the app. |
| `modules/analysis/dataset.py` | Build one unified WASH dataset (indicator, location, year, value) from the World Bank and UN SDG API frames. |
| `modules/analysis/forecast.py` | Linear-trend projection of WASH series with prediction intervals (stdlib, numpy and pandas only). |
| `modules/analysis/importer.py` | Read, clean and summarize user-provided tables (CSV, Excel, JSON). Pure functions, no Streamlit, no disk writes. |
| `modules/analysis/indicators.py` | Small helpers to read the latest figure of one series from the unified dataset. |
| `modules/analysis/quality.py` | Consistency checks on the unified WASH dataset (pure functions, no I/O). |
| `modules/i18n/__init__.py` | Minimal i18n helper: one JSON dictionary per language, French fallback. |
| `modules/reports/__init__.py` | Report-generation package. |
| `modules/reports/pdf.py` | Build PDF reports for imported user data with ReportLab. |
| `modules/services/__init__.py` | Service-layer package. |
| `modules/services/sdg.py` | UN SDG API (UNSD) client. SDG 6.1.1 and 6.2.1 series come from WHO/UNICEF JMP estimates. |
| `modules/services/storage.py` | SQLite storage for the unified WASH dataset (standard library plus pandas). |
| `modules/services/worldbank.py` | World Bank Indicators API (v2) client. The WASH indicators below are sourced from WHO/UNICEF JMP. |
| `modules/ui/__init__.py` | (none) |
| `modules/ui/auth.py` | Authentication helpers on top of Streamlit's OIDC login (st.login). Pages protected by require_login fail closed. |
| `modules/ui/charts.py` | Shared Plotly behavior: one hover, cursor and legend policy for every chart of the app. |
| `modules/ui/data.py` | Shared data access for pages: builds the dataset on first use and caches it by database modification time. |
| `modules/ui/images.py` | (none) |
| `modules/ui/layout.py` | Shared Streamlit page setup. |
| `modules/ui/loading.py` | Themed loading indicator for long operations (the CSS lives in modules/ui/style.py). |
| `modules/ui/style.py` | Shared CSS styling based on the project theme. |
| `pages/0_home.py` | Public home page with data-backed WASH indicators. |
| `pages/1_dashboard.py` | Historical WASH dashboard. |
| `pages/2_import.py` | User file import, cleaning and summary indicators. |

## Import cycles

None.

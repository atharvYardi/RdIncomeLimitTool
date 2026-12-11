# RD Income Limit Package Generator — Web Migration

Read-only references:

- **Desktop logic:** `../RD_Income_Limit_Tool/` (`rd_income_tool` package)
- **UI reference:** `../angular-home-rent-tool/` (not modified)

## Desktop tabs → web

| Tab | Web |
|-----|-----|
| Building & Voyager Mapping | Tab 1 |
| Income Limits & Package | Tab 2 |

## API workflow

`RdIncomeWorkflow` in `backend/app/adapters/workflow.py` mirrors `rd_income_tool.main_window.MainApp` sequences, calling:

- `compliance_import`, `county_lookup`, `filter_mapping`, `home_codes`, `master_income`, `package_sql`

## Environment

Same variables as desktop (`RD_INCOME_TOOL_*`). See `.env.example`.

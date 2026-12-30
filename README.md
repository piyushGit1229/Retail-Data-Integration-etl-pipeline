# Retail ETL Pipeline

A modular ETL (Extract, Transform, Load) pipeline built in Python that extracts raw retail CSV datasets, transforms them into a clean star-schema model using Pandas, and loads the resulting fact and dimension tables into PostgreSQL via SQLAlchemy.

---

## Project Overview

This project models a practical retail data engineering workflow using three raw CSV sources covering weekly store-department sales, store metadata, and external economic/weather features. All file paths are resolved dynamically relative to the project root using `pathlib.Path`, so the pipeline runs reliably across operating systems and from any working directory without editing hardcoded paths.

---

## Project Structure

```text
Retail_ETL/
├── data/
│   ├── Features_dataset.csv   # External features per store and week
│   ├── sales_dataset.csv      # Weekly sales per store and department
│   └── stores_dataset.csv     # Store metadata (type and size)
├── etl/
│   ├── __init__.py            # Exposes extract_data, transform_data, load_data
│   ├── extract.py             # Reads raw CSVs using portable project-relative paths
│   ├── transform.py           # Parses dates, drops markdown columns, builds star schema
│   └── load.py                # Loads tables into PostgreSQL inside a transaction
├── .gitignore
├── main.py                    # End-to-end pipeline entry point
├── requirements.txt           # Python dependencies
└── README.md
```

---

## Pipeline Architecture

```text
data/
├── Features_dataset.csv
├── sales_dataset.csv
└── stores_dataset.csv
        │
        ▼
etl/extract.py     → Reads CSV files into Pandas DataFrames and prints schema previews
        │
        ▼
etl/transform.py   → Cleans columns, parses dates, builds fact & dimension tables
        │
        ▼
etl/load.py        → Writes tables to PostgreSQL (public schema) via SQLAlchemy
        │
        ▼
main.py            → Orchestrates the full ETL pipeline end-to-end
```

---

## Data Sources

| File | Rows | Columns | Date Format & Range | Description |
|------|-----:|--------:|---------------------|-------------|
| `data/sales_dataset.csv` | 421,570 | 5 | `DD/MM/YYYY` (`2010-02-05` to `2012-10-26`) | Weekly sales per store and department (`Store`, `Dept`, `Date`, `Weekly_Sales`, `IsHoliday`) |
| `data/stores_dataset.csv` | 45 | 3 | — | Store metadata (`Store`, `Type`, `Size`) |
| `data/Features_dataset.csv` | 8,190 | 12 | `YYYY-MM-DD` (`2010-02-05` to `2013-07-26`) | Store-level temperature, fuel price, markdowns (`MarkDown1`–`MarkDown5`), CPI, unemployment, and holiday flag |

---

## Transformation Details

`etl/transform.py` performs the following steps without mutating the input DataFrames:

1. **Date parsing** — Converts `Date` to `datetime` in both `Features_dataset.csv` (standard ISO format) and `sales_dataset.csv` (`dayfirst=True`).
2. **Column cleanup** — Drops `MarkDown1` through `MarkDown5` from the features dataset (`errors="ignore"`).
3. **Deduplication** — Removes duplicate rows and resets indices when building dimension tables.
4. **Date features** — Extracts `year`, `month`, and ISO `week` from unique `(Date, IsHoliday)` rows in the sales dataset.
5. **Column normalization** — Converts all column names to lowercase across every output table for consistent SQL querying.

> **Note:** Missing values in `cpi` and `unemployment` (585 nulls each in `dim_feature`) are intentionally preserved as `NULL` in PostgreSQL rather than imputed.

---

## Data Warehouse Schema (Star Schema)

All tables are loaded into the `public` schema using `if_exists="replace"` and `index=False` inside a single SQLAlchemy transaction (`engine.begin()`).

| Table | Type | Rows | Columns |
|-------|------|-----:|---------|
| `fact_sales` | Fact | 421,570 | `store`, `dept`, `date`, `weekly_sales`, `isholiday` |
| `dim_store` | Dimension | 45 | `store`, `type`, `size` |
| `dim_date` | Dimension | 143 | `date`, `isholiday`, `year`, `month`, `week` |
| `dim_feature` | Dimension | 8,190 | `store`, `date`, `temperature`, `fuel_price`, `cpi`, `unemployment`, `isholiday` |

---

## Tech Stack

- **Python 3** — Core pipeline orchestration and path handling (`pathlib`, `os`)
- **Pandas** — CSV extraction, date parsing, and star-schema transformation
- **SQLAlchemy** — Safe URL construction (`URL.create`) and transactional database loading
- **PostgreSQL** — Target relational data warehouse
- **psycopg2-binary** — PostgreSQL database adapter

---

## How to Run

### 1. Clone the repository

```bash
git clone https://github.com/Robin6551/retail-etl-project.git
cd retail-etl-project
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create the PostgreSQL database

Make sure PostgreSQL is running and create the target database (default name: `retail_project`):

```sql
CREATE DATABASE retail_project;
```

### 4. Configure database credentials

`etl/load.py` reads configuration from environment variables so credentials never need to be hardcoded. Passwords containing special characters are safely URL-encoded via `sqlalchemy.engine.URL.create`.

**Option A — Individual variables (defaults shown):**

| Variable | Default |
|----------|---------|
| `DB_USER` | `postgres` |
| `DB_PASSWORD` | `your_password` |
| `DB_HOST` | `localhost` |
| `DB_PORT` | `5432` |
| `DB_NAME` | `retail_project` |

PowerShell:
```powershell
$env:DB_USER = "postgres"
$env:DB_PASSWORD = "your_actual_password"
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"
$env:DB_NAME = "retail_project"
```

Bash / macOS / Linux:
```bash
export DB_USER="postgres"
export DB_PASSWORD="your_actual_password"
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="retail_project"
```

**Option B — Full connection URI:**

PowerShell:
```powershell
$env:DATABASE_URL = "postgresql://postgres:your_actual_password@localhost:5432/retail_project"
```

Bash / macOS / Linux:
```bash
export DATABASE_URL="postgresql://postgres:your_actual_password@localhost:5432/retail_project"
```

### 5. Run the pipeline

```bash
python main.py
```

Because `etl/extract.py` resolves `data/` relative to its own file location (`Path(__file__).resolve().parent.parent / "data"`), this works regardless of your current working directory.

---

## Author

**Robin**
- GitHub: [@Robin6551](https://github.com/Robin6551)
- Location: UAE
- Stack: Python | SQL | PostgreSQL | Power BI | Excel

---

*This project is part of my data engineering portfolio built through self-directed learning.*

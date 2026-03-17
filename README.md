# CALM BPML Transformer

Transforms a **Customer BPML (Business Process Modeling Language) Excel file** into the **SAP Cloud ALM (CALM) Process Hierarchy Template** format. The tool reads a 5-level hierarchy from your Excel, normalizes titles, assigns hierarchy numbers (e.g. `1`, `1.1`, `1.1.1.4`), and optionally splits long titles into multiple rows with sequential numbers.

## Features

- **Hierarchy extraction**: Reads L1–L5 columns from the input Excel and builds a process hierarchy.
- **Title normalization**: Converts "&" to "and", normalizes hyphens and spacing, applies title case.
- **CALM template output**: Writes Hierarchy, Title, Description, and External Reference columns to Excel.
- **Optional long-title splitting**: With `--split-long-titles`, titles longer than 255 characters are split into multiple rows; continuation lines include the descriptive title prefix for clarity.

## Prerequisites

- **Python 3.8+** (3.10+ recommended)
- **pip** (Python package installer)

Ensure Python is on your system PATH. On Windows you can use the **Python launcher** (`py`) if `python` is not available.

## Installation

### 1. Open a terminal in the project folder

```bash
cd path\to\calm-bpml-transformer
```

### 2. (Optional) Create and activate a virtual environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

If `python` is not found, try `py -m venv venv` on Windows.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

This installs `pandas`, `openpyxl`, and `python-dotenv`.

## Input Excel format

The input Excel file must contain columns that map to the 5 hierarchy levels. The default mapping in the application is:

| Expected column name in Excel | Level |
|-------------------------------|--------|
| L1(Syngenta Stream)           | L1    |
| L2 (Process Area)             | L2    |
| L3 (Business Area)            | L3    |
| L4 (Processes)                | L4    |
| L5(Scenarios)                 | L5    |

Only these five columns are used. Rows where all L1–L5 cells are empty are skipped.

## Steps to execute the application

### Basic run (one row per path)

1. Place your BPML Excel file in a known location (e.g. `input/Finance_BPML.xlsx`).
2. From the **project root** (`calm-bpml-transformer`), run:

   **Using `python`:**
   ```bash
   python -m scripts.run_transform --input input/Finance_BPML.xlsx --output output/CALM_Transformed_Output.xlsx
   ```

   **Using Python launcher on Windows (if `python` is not on PATH):**
   ```bash
   py -m scripts.run_transform --input input/Finance_BPML.xlsx --output output/CALM_Transformed_Output.xlsx
   ```

   **Short flags:**
   ```bash
   python -m scripts.run_transform -i input/Finance_BPML.xlsx -o output/CALM_Transformed_Output.xlsx
   ```

3. The script logs progress (rows loaded, hierarchy nodes generated, output path). The output file is written to the path given by `--output` (default: `output/CALM_Transformed_Output.xlsx`). Create the `output` folder if it does not exist; the application will create it when possible.

### Run with long-title splitting

To split titles longer than 255 characters into multiple rows (with sequential hierarchy numbers and the title repeated on continuation lines), add the `--split-long-titles` flag:

```bash
python -m scripts.run_transform --input input/Finance_BPML.xlsx --output output/CALM_Transformed_Output.xlsx --split-long-titles
```

Example outcome for one long title:

- **1.1.1.1.20** → (Indirect Tax)Indirect Tax Returns And Reporting 1100, 1300, … 7590  
- **1.1.1.1.21** → (Indirect Tax)Indirect Tax Returns And Reporting 7600  

### Command-line options

| Option | Short | Required | Default | Description |
|--------|--------|----------|---------|-------------|
| `--input` | `-i` | Yes | — | Path to the customer BPML Excel file. |
| `--output` | `-o` | No | `output/CALM_Transformed_Output.xlsx` | Path for the output Excel file. |
| `--split-long-titles` | — | No | Off | Split titles &gt; 255 chars into multiple rows with sequential hierarchy numbers; continuation lines include the title prefix. |

### Reverting to previous behavior

- **Without long-title splitting**: Omit `--split-long-titles`. You get one row per hierarchy path and titles are not split.
- **With long-title splitting**: Use `--split-long-titles` as shown above.

## Output

- **File**: Excel (`.xlsx`) with columns: **Hierarchy**, **Title**, **Description**, **External Reference Name**, **External Reference ID**, **External Reference URL**.
- **Hierarchy**: Numbering like `1`, `1.1`, `1.1.1`, `1.1.1.1.20`, etc., reflecting the process tree.
- **Title**: Normalized (and optionally split) text for each node. Description and External Reference fields are left empty by the transformer.

## Troubleshooting

- **"python is not available in the path"**  
  Use the Python launcher: `py -m scripts.run_transform ...` (Windows). Or activate your virtual environment where Python is configured, or add your Python installation to the system PATH.

- **"No module named 'app'"**  
  Run the command from the **project root** (`calm-bpml-transformer`), not from inside `scripts/` or `app/`.

- **Missing columns in input**  
  Ensure the Excel file has columns matching the names in `app/config.py` (`LEVEL_COLUMNS`). Header names must match exactly (including spaces and parentheses).

- **Output directory**  
  If the output path includes a directory (e.g. `output/`), that directory will be created if it does not exist.

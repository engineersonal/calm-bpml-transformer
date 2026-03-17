from pathlib import Path
import pandas as pd


class ExcelWriter:

    def __init__(self, filepath):
        # Convert string to Path safely
        self.filepath = Path(filepath)

    def save(self, df: pd.DataFrame):
        # Ensure output directory exists
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

        # Write Excel
        df.to_excel(self.filepath, index=False)
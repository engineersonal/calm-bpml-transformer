import pandas as pd


class ExcelReader:

    def __init__(self, filepath, column_mapping):
        self.filepath = filepath
        self.column_mapping = column_mapping

    def load(self):
        df = pd.read_excel(self.filepath)

        # Rename L1–L5 columns
        df = df.rename(columns=self.column_mapping)

        df = df[["L1", "L2", "L3", "L4", "L5"]]

        # Remove fully empty rows
        df = df.dropna(how="all")

        return df
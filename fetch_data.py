"""
fetch_data.py - 1: Read and check the 3 CSV files (datasets).

Run it:  python fetch_data.py
"""

# ----- Imports -----

from pathlib import Path
import pandas as pd

# ----- Settings -----

DATA_FOLDER = Path(__file__).parent / "DATA"

# ----- Class -----

class RecordSource:
    """Keep the filename and required columns for one CSV file together."""

    def __init__(self,filename,keep):
        self.path = DATA_FOLDER / filename
        self.keep = keep

    def load(self):
        """Read the CSV and keep the required columns."""
        df = pd.read_csv(self.path)
        df = df[self.keep]
        return df

# ----- Instances -----

# AI and Data Science: Student Performance Data
ai_ds = RecordSource('ai_ds.csv',
                    ['student_id','subject','class_group','study_hours','attendance_pct','score'])

# Cyber Security: Login Activity Logs
cyber_security = RecordSource('cyber_security.csv',
                              ['log_id','log_time','account','service','device','failed_logins'])

# IT: Server and Service Status Readings
it = RecordSource('it.csv',
                  ['check_id','checked_at','server','service','location','missed_checks'])

# ----- Data Checks -----

def check_data(source):
    """Print a preview of one CSV and check the required conditions or the file problem."""

    try:
        # Load the dataset and display the first 5 records.
        df = source.load()
        print(source.path.name,df.shape)
        print(df.head())

        # Identify numerical and non-numerical columns.
        numbers = df.select_dtypes('number').columns.tolist()
        texts = df.select_dtypes(exclude = 'number').columns.tolist()

        # Check the dataset requirements.
        print('\nAt least 50 rows: ',len(df) >= 50)
        print('\nAt least one number column: ',len(numbers) >= 1)
        print('Number columns: ',numbers)
        print('\nAt least one text column: ',len(texts) >= 1)
        print('Text columns: ',texts)
        print('\n12 columns or fewer: ',df.shape[1] <= 12)

        # Check for missing values.
        print('\nMissing values per column: ')
        print(df.isna().sum())
        print()

    except (OSError,KeyError,ValueError) as error:
        print(source.path.name,error)

# ----- Main Program -----

if __name__ == "__main__":
    check_data(ai_ds)
    check_data(cyber_security)
    check_data(it)
import pandas as pd
import shutil
import numpy as np
from pathlib import Path
from config import INPUT_FILE, OUTPUT_FILE, FORCE_REPROCESS, ENABLE_MANUAL_REVIEW
from logger import log_session, log_error

class ExcelReader:
    def __init__(self):
        self.input_file = INPUT_FILE
        self.output_file = OUTPUT_FILE
        self.df = None

    def load_data(self):
        try:
            # If the output file already exists, load it so we don't lose past progress!
            file_to_load = self.output_file if self.output_file.exists() else self.input_file
            
            # Check file extension and load accordingly
            if file_to_load.suffix.lower() in ['.xls', '.html']:
                try:
                    self.df = pd.read_excel(file_to_load, engine='xlrd')
                    log_session(f"Loaded {file_to_load} using xlrd.")
                except Exception as e:
                    if "Expected BOF record" in str(e):
                        log_session(f"Detected HTML file disguised as XLS. Falling back to pd.read_html.")
                        dfs = pd.read_html(file_to_load)
                        self.df = dfs[0]
                    else:
                        raise
            else:
                self.df = pd.read_excel(file_to_load, engine='openpyxl')
                log_session(f"Loaded {file_to_load} using openpyxl.")
                
            # Ensure Latitude and Longitude columns exist
            if 'Latitude' not in self.df.columns:
                self.df['Latitude'] = np.nan
            if 'Longitude' not in self.df.columns:
                self.df['Longitude'] = np.nan
            if 'Remark' not in self.df.columns:
                self.df['Remark'] = ""
                
            return True
        except Exception as e:
            log_error(f"Error loading Excel file: {e}")
            return False

    def get_pending_rows(self, processed_status_map):
        """
        Returns a list of dictionaries for rows that need processing.
        """
        pending = []
        for index, row in self.df.iterrows():
            row_num = index + 2
            
            lat_empty = pd.isna(row.get('Latitude')) or str(row.get('Latitude')).strip() == ''
            lon_empty = pd.isna(row.get('Longitude')) or str(row.get('Longitude')).strip() == ''
            
            if not (lat_empty or lon_empty):
                continue
                
            status = processed_status_map.get(row_num)
            if status == 'SUCCESS':
                continue
                
            if not FORCE_REPROCESS and status in ['FAILED', 'MANUAL_REVIEW']:
                continue
                
            def get_val(col):
                val = row.get(col, '')
                return '' if pd.isna(val) else str(val).strip()

            pending.append({
                'row_number': row_num,
                'building_name': get_val('Building Name'),
                'address': get_val('Address'),
                'area': get_val('Area'),
                'taluka': get_val('Taluka'),
                'city': get_val('City'),
                'district': get_val('District'),
                'state': get_val('State'),
                'pincode': get_val('Pincode')
            })
            
        return pending

    def update_row(self, row_number, latitude, longitude, confidence):
        idx = row_number - 2
        
        if 0 <= idx < len(self.df):
            self.df.at[idx, 'Latitude'] = latitude
            self.df.at[idx, 'Longitude'] = longitude
            self.df.at[idx, 'Remark'] = f"Confidence: {confidence}"

    def save_output(self):
        try:
            self.df.to_excel(self.output_file, index=False, engine='openpyxl')
            log_session(f"Successfully saved updated data to {self.output_file}")
            return True
        except Exception as e:
            log_error(f"Error saving output Excel file: {e}")
            return False

import pandas as pd
import streamlit as st


def _get_file_extension(uploaded_file):
    """Resolves the lowercase file extension from an UploadedFile or a path string."""
    name = getattr(uploaded_file, "name", uploaded_file)
    if not isinstance(name, str) or "." not in name:
        return ""
    return name.rsplit(".", 1)[-1].lower()


def _load_csv(uploaded_file):
    """Loads a CSV file-like object or path into a pandas DataFrame with encoding detection."""
    encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']

    for encoding in encodings:
        try:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)
            return pd.read_csv(uploaded_file, encoding=encoding)
        except UnicodeDecodeError:
            continue
        except Exception as e:
            st.error(f"Error reading CSV with {encoding}: {str(e)}")
            return None

    st.error("Could not decode the CSV file. Please ensure it's a valid CSV with standard encoding.")
    return None


def _load_excel(uploaded_file):
    """Loads an Excel (.xlsx/.xls) file-like object or path into a pandas DataFrame."""
    try:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        return pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Error reading Excel file: {str(e)}")
        return None


def _load_json(uploaded_file):
    """Loads a JSON file-like object or path into a pandas DataFrame."""
    try:
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        df = pd.read_json(uploaded_file)
        if not isinstance(df, pd.DataFrame):
            df = pd.DataFrame(df)
        return df
    except ValueError as e:
        st.error(f"Error reading JSON file: {str(e)}. Ensure it contains a list of records or a records-like object.")
        return None
    except Exception as e:
        st.error(f"Error reading JSON file: {str(e)}")
        return None


@st.cache_data(show_spinner="Loading data...")
def load_data(uploaded_file):
    """Loads a CSV, Excel (.xlsx/.xls), or JSON file (file-like object or path) into a pandas DataFrame."""
    extension = _get_file_extension(uploaded_file)

    if extension in ("xlsx", "xls"):
        return _load_excel(uploaded_file)
    if extension == "json":
        return _load_json(uploaded_file)
    if extension == "csv" or extension == "":
        return _load_csv(uploaded_file)

    st.error(f"Unsupported file type: .{extension}. Please upload a CSV, Excel, or JSON file.")
    return None

def get_dataframe_info(df):
    """Returns basic information about the dataframe."""
    return {
        "shape": df.shape,
        "columns": df.columns.tolist(),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicates": df.duplicated().sum(),
        "memory_usage": df.memory_usage(deep=True).sum() / 1024**2 # in MB
    }

def get_data_preview(df, rows=10):
    """Returns a limited preview of the dataset."""
    return df.head(rows)

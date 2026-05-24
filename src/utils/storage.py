from pathlib import Path
from typing import List, Optional

import pandas as pd


def load_parquet(filename: str, data_dir: str = "data") -> pd.DataFrame:
    """Load a Parquet file from the data directory."""
    path = Path(data_dir) / filename
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    return pd.read_parquet(path, engine="pyarrow")


def save_parquet(df: pd.DataFrame, filename: str, data_dir: str = "data") -> Path:
    """Save a DataFrame to Parquet in the data directory."""
    path = Path(data_dir) / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path, index=False, engine="pyarrow")
    return path


def list_datasets(data_dir: str = "data") -> List[str]:
    """Return a list of Parquet filenames in the data directory."""
    path = Path(data_dir)
    if not path.exists():
        return []
    return sorted(p.name for p in path.glob("*.parquet"))

import pandas as pd
import re
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings("ignore")

BASE_DATE_STR = "29/11/2025"
BASE_DATE_OBJ = datetime.strptime(BASE_DATE_STR, "%d/%m/%Y")

NOISE_VALUES = {"----", "====", "####"}


# =====================================================
# CLEAN ID LIST
# =====================================================

def clean_id_list(text):
    if pd.isna(text):
        return []

    parts = re.split(r"[,\n]", str(text))
    return [p.strip() for p in parts if p.strip() and p.strip() not in NOISE_VALUES]


def normalize_columns(df, aliases, workbook_name):
    columns = {str(column).strip().casefold(): column for column in df.columns}
    rename = {}

    for target, names in aliases.items():
        source = next(
            (columns[name.casefold()] for name in names if name.casefold() in columns),
            None,
        )
        if source is not None and source != target:
            rename[source] = target

    normalized = df.rename(columns=rename)
    missing = [target for target in aliases if target not in normalized.columns]
    if missing:
        available = ", ".join(str(column) for column in df.columns)
        raise ValueError(
            f"{workbook_name} is missing required columns: {', '.join(missing)}. "
            f"Available columns: {available}"
        )

    return normalized


# =====================================================
# TIME HANDLING
# =====================================================

def extract_time_cst(text_ist, date_str, is_end=False):
    if pd.isna(text_ist):
        return None

    matches = re.findall(r"(?<!\d)\d{3,4}(?!\d)", str(text_ist))
    if not matches:
        return None

    time_str = (matches[-1] if is_end else matches[0]).zfill(4)
    parsed_date = pd.to_datetime(date_str, dayfirst=True).strftime("%d/%m/%Y")
    dt_ist = datetime.strptime(f"{parsed_date} {time_str}", "%d/%m/%Y %H%M")

    return dt_ist + timedelta(hours=2, minutes=30)


def parse_raw_cst_time(time_str):
    try:
        if pd.isna(time_str) or str(time_str) in NOISE_VALUES:
            return pd.NaT

        if isinstance(time_str, datetime):
            time_part = time_str.time()
        elif hasattr(time_str, "hour") and hasattr(time_str, "minute"):
            time_part = time_str
        else:
            value = str(time_str).strip()
            try:
                time_part = datetime.strptime(value, "%H:%M:%S").time()
            except ValueError:
                time_part = datetime.strptime(value, "%H:%M").time()
        return datetime.combine(BASE_DATE_OBJ.date(), time_part)
    except (TypeError, ValueError):
        return pd.NaT


# =====================================================
# FILTERING
# =====================================================

def filter_by_ids(df_raw, flight_codes, tracking_ids):
    return df_raw[
        df_raw["flight_code"].astype(str).isin(flight_codes)
        | df_raw["tracking_id"].astype(str).isin(tracking_ids)
    ].copy()


def filter_by_time(df, start_cst, end_cst):
    strict = df[(df["DT_CST"] >= start_cst) & (df["DT_CST"] <= end_cst)]

    if not strict.empty:
        return strict

    buffer_start = start_cst - timedelta(hours=1)
    buffer_end = end_cst + timedelta(hours=1)

    return df[(df["DT_CST"] >= buffer_start) & (df["DT_CST"] <= buffer_end)]


# =====================================================
# MAIN PROCESSOR
# =====================================================

def process_files(gt_file, raw_file, output_file):
    df_gt = pd.read_excel(gt_file)
    df_gt = normalize_columns(
        df_gt,
        {
            "record_date": ("record_date", "Date"),
            "start_time_ist": ("start_time_ist", "Appeared at the time in IST"),
            "end_time_ist": ("end_time_ist", "Disappeared at the time in IST"),
            "flight_code": ("flight_code", "ICAO"),
            "tracking_id": ("tracking_id", "TAN"),
        },
        "Reference workbook",
    )

    raw_sheets = pd.read_excel(raw_file, sheet_name=None)
    df_raw = pd.concat(raw_sheets.values(), ignore_index=True)
    df_raw = normalize_columns(
        df_raw,
        {
            "timestamp": ("timestamp", "TIME (CST)"),
            "flight_code": ("flight_code", "ICAO"),
            "tracking_id": ("tracking_id", "TAN"),
        },
        "Sensor workbook",
    )
    df_raw["DT_CST"] = df_raw["timestamp"].apply(parse_raw_cst_time)

    processed = 0

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

        for idx, gt_row in df_gt.iterrows():

            # Extract IDs
            target_codes = clean_id_list(gt_row["flight_code"])
            target_tracks = clean_id_list(gt_row["tracking_id"])

            if not target_codes and not target_tracks:
                continue

            # Extract times
            start_cst = extract_time_cst(
                gt_row["start_time_ist"], gt_row["record_date"]
            )
            end_cst = extract_time_cst(
                gt_row["end_time_ist"], gt_row["record_date"], True
            )

            if not start_cst or not end_cst:
                continue

            # Filter by IDs
            candidates = filter_by_ids(df_raw, target_codes, target_tracks)
            if candidates.empty:
                continue

            # Filter by time
            final_rows = filter_by_time(candidates, start_cst, end_cst)
            if final_rows.empty:
                continue

            # Sort + cleanup
            final_rows = final_rows.sort_values(by="DT_CST")
            final_rows = final_rows.drop(columns=["DT_CST"])

            # Write sheet
            sheet_name = f"Flight_{processed+1}"
            final_rows.to_excel(writer, sheet_name=sheet_name, index=False)

            processed += 1

    return processed
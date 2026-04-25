import io
import pandas as pd
from typing import Tuple
from .config import REQUIRED_COLUMNS, VALID_SEGMENTS
from .models import CustomerRow, UploadResponse


def parse_csv(content: bytes) -> Tuple[list[CustomerRow], UploadResponse]:
    """Parse and validate uploaded CSV bytes. Returns valid rows and a summary."""
    try:
        df = pd.read_csv(io.BytesIO(content))
    except Exception as e:
        raise ValueError(f"Could not parse CSV file: {e}")

    # Normalize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

    warnings: list[str] = []
    valid_rows: list[CustomerRow] = []
    skipped = 0

    for idx, row in df.iterrows():
        row_num = idx + 2  # 1-based, accounting for header
        issues = []

        customer_id = str(row.get("customer_id", "")).strip()
        name = str(row.get("name", "")).strip()
        email = str(row.get("email", "")).strip()
        purchase_history = str(row.get("purchase_history", "")).strip()
        segment = str(row.get("segment", "")).strip().lower()

        if not customer_id or customer_id == "nan":
            issues.append("missing customer_id")
        if not name or name == "nan":
            issues.append("missing name")
        if not email or email == "nan" or "@" not in email:
            issues.append("invalid or missing email")
        if not purchase_history or purchase_history == "nan":
            issues.append("missing purchase_history")
        if segment not in VALID_SEGMENTS:
            issues.append(f"invalid segment '{segment}' (must be budget/mid/premium)")

        if issues:
            warnings.append(f"Row {row_num} skipped — {'; '.join(issues)}")
            skipped += 1
            continue

        valid_rows.append(CustomerRow(
            customer_id=customer_id,
            name=name,
            email=email,
            purchase_history=purchase_history,
            segment=segment,
        ))

    preview = [r.model_dump() for r in valid_rows[:5]]

    response = UploadResponse(
        total_rows=len(df),
        valid_rows=len(valid_rows),
        skipped_rows=skipped,
        preview=preview,
        warnings=warnings,
    )
    return valid_rows, response

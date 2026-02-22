"""Lead generator utility that keeps only essential lead fields and stores them in Google Sheets."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict



ESSENTIAL_FIELDS = ("name", "occupation", "phone_number", "email")


@dataclass(frozen=True)
class Lead:
    name: str
    occupation: str
    phone_number: str
    email: str


class LeadValidationError(ValueError):
    """Raised when required lead fields are missing or empty."""


def extract_essential_lead_data(raw_lead: Dict[str, Any]) -> Lead:
    """Return only essential fields from a lead payload.

    Args:
        raw_lead: A dictionary containing lead fields.

    Returns:
        A validated Lead dataclass containing only name, occupation,
        phone_number and email.

    Raises:
        LeadValidationError: If any required field is missing or empty.
    """

    normalized = {}
    missing_fields = []

    for field in ESSENTIAL_FIELDS:
        value = raw_lead.get(field)
        cleaned = str(value).strip() if value is not None else ""
        if not cleaned:
            missing_fields.append(field)
        else:
            normalized[field] = cleaned

    if missing_fields:
        raise LeadValidationError(
            f"Missing required lead fields: {', '.join(missing_fields)}"
        )

    return Lead(
        name=normalized["name"],
        occupation=normalized["occupation"],
        phone_number=normalized["phone_number"],
        email=normalized["email"],
    )


def _build_gspread_client():
    """Build a gspread client using environment-provided service account credentials."""

    import gspread
    from google.oauth2.service_account import Credentials

    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not credentials_path:
        raise EnvironmentError(
            "GOOGLE_APPLICATION_CREDENTIALS is required and must point to a service account JSON file."
        )

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    credentials = Credentials.from_service_account_file(credentials_path, scopes=scopes)
    return gspread.authorize(credentials)


def append_lead_to_google_sheet(lead: Lead, sheet_id: str, worksheet_name: str = "Sheet1") -> None:
    """Append a single lead row (name, occupation, phone_number, email) to a Google Sheet."""

    client = _build_gspread_client()
    spreadsheet = client.open_by_key(sheet_id)
    worksheet = spreadsheet.worksheet(worksheet_name)
    worksheet.append_row([lead.name, lead.occupation, lead.phone_number, lead.email])


def save_lead(raw_lead: Dict[str, Any], sheet_id: str, worksheet_name: str = "Sheet1") -> Lead:
    """Extract essential fields from raw lead data and store them in Google Sheets."""

    lead = extract_essential_lead_data(raw_lead)
    append_lead_to_google_sheet(lead, sheet_id=sheet_id, worksheet_name=worksheet_name)
    return lead


if __name__ == "__main__":
    # Example usage
    sample_lead = {
        "name": "Aisha Khan",
        "occupation": "Product Manager",
        "phone_number": "+1-555-123-4567",
        "email": "aisha@example.com",
        "company": "Ignored Co.",
    }

    spreadsheet_id = os.getenv("GOOGLE_SHEET_ID", "")
    if not spreadsheet_id:
        raise EnvironmentError("Set GOOGLE_SHEET_ID before running this script.")

    saved = save_lead(sample_lead, sheet_id=spreadsheet_id)
    print(f"Lead saved: {saved}")

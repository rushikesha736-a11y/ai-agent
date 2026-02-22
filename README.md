# Lead Generator

This project creates a lead generator utility that:

1. Accepts lead input data.
2. Keeps only essential fields:
   - `name`
   - `occupation`
   - `phone_number`
   - `email`
3. Stores those fields in Google Sheets.

## Setup

```bash
pip install -r requirements.txt
```

Set environment variables:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account.json"
export GOOGLE_SHEET_ID="your_google_sheet_id"
```

## Usage

Run the script directly:

```bash
python lead_generator.py
```

Or import in your code:

```python
from lead_generator import save_lead

raw_lead = {
    "name": "John Doe",
    "occupation": "Designer",
    "phone_number": "+1-222-333-4444",
    "email": "john@example.com",
    "extra_field": "ignored",
}

save_lead(raw_lead, sheet_id="your_google_sheet_id", worksheet_name="Sheet1")
```

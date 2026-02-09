# Charity Connect - CSR Management Platform Demo

This is a demo application for a CSR Management Platform connecting Companies and NGOs.

## Features
- **Company**: Donate, Track Projects, Download CSR Reports.
- **NGO**: List Projects, Post Updates, Verified Profile.
- **Individual**: Donate Clothes/Books.

## How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python app.py
   ```
3. Open the browser at the provided URL (usually `http://127.0.0.1:5000`).

## Notes
- Uses SQLite database (`csr.db`).
- Uploads are stored in `static/uploads`.
- Payments are simulated.

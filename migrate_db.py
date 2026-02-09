from models import db, Project, Donation, IndividualDonation, NGORating, User, NGOProfile, CompanyProfile, IndividualProfile
from app import app
import sqlite3
import os

def update_schema():
    db_path = os.path.join('instance', 'csr.db')
    if not os.path.exists(db_path):
        print("Database does not exist. It will be created by app.py")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Add ngo_id to IndividualDonation if not exists
    try:
        cursor.execute("ALTER TABLE individual_donation ADD COLUMN ngo_id INTEGER REFERENCES ngo_profile(id)")
        print("Added ngo_id to individual_donation")
    except sqlite3.OperationalError:
        print("ngo_id already exists in individual_donation or table doesn't exist")

    # Create NGORating table if not exists
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ngo_rating (
        id INTEGER PRIMARY KEY,
        ngo_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        rating INTEGER NOT NULL,
        comment TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(ngo_id) REFERENCES ngo_profile(id),
        FOREIGN KEY(user_id) REFERENCES user(id)
    )
    """)
    print("Checked/Created ngo_rating table")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    update_schema()

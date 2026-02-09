from app import app, db
try:
    with app.app_context():
        db.create_all()
        print("Database connection successful. Tables created.")
except Exception as e:
    print(f"Database Error: {e}")

try:
    import fpdf
    print("FPDF imported successfully.")
except ImportError:
    print("FPDF missing.")

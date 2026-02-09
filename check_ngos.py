from app import app
from models import db, User, NGOProfile

with app.app_context():
    ngos = User.query.filter_by(role='ngo').all()
    for ngo in ngos:
        print(f"NGO Name: {ngo.name}")

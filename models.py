from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# User Model (Handles all login types)
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'company', 'ngo', or 'individual'

    # Relationships
    company_profile = db.relationship('CompanyProfile', backref='user', uselist=False)
    ngo_profile = db.relationship('NGOProfile', backref='user', uselist=False)
    individual_profile = db.relationship('IndividualProfile', backref='user', uselist=False)

# Individual Specific Details
class IndividualProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    phone = db.Column(db.String(20))
    city = db.Column(db.String(100))
    address = db.Column(db.Text)
    donation_preferences = db.Column(db.String(200)) # comma-separated: Money, Clothes, etc.

# Company Specific Details
class CompanyProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    cin_number = db.Column(db.String(50))
    registered_address = db.Column(db.Text)
    contact_person_name = db.Column(db.String(100))
    contact_person_email = db.Column(db.String(100))
    contact_person_phone = db.Column(db.String(20))
    financial_year = db.Column(db.String(20), default='2024-25')
    csr_obligation = db.Column(db.Float, default=0.0)
    authorized_signatory = db.Column(db.String(100))
    board_resolution_path = db.Column(db.String(200))
    csr_policy_path = db.Column(db.String(200))

# NGO Specific Details
class NGOProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Basic Info
    registration_type = db.Column(db.String(50)) # Trust, Society, Section 8
    registration_number = db.Column(db.String(100))
    year_of_establishment = db.Column(db.String(10))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    focus_areas = db.Column(db.String(200)) # Primary Cause
    description = db.Column(db.Text)
    
    # Contact Info
    contact_person_name = db.Column(db.String(100))
    contact_person_phone = db.Column(db.String(20))
    official_email = db.Column(db.String(100))
    office_address = db.Column(db.Text)
    
    # Compliance section
    has_12a = db.Column(db.Boolean, default=False)
    has_80g = db.Column(db.Boolean, default=False)
    has_csr1 = db.Column(db.Boolean, default=False)
    fcra_status = db.Column(db.String(50), default='Not Applicable') # Yes, No, Not Applicable
    
    # Document Paths
    cert_12a_path = db.Column(db.String(200))
    cert_80g_path = db.Column(db.String(200))
    cert_csr1_path = db.Column(db.String(200))
    cert_fcra_path = db.Column(db.String(200))
    cancelled_cheque_path = db.Column(db.String(200))
    
    # Bank Details
    bank_name = db.Column(db.String(100))
    account_holder_name = db.Column(db.String(100))
    account_number = db.Column(db.String(50))
    ifsc_code = db.Column(db.String(20))
    
    # Branding
    logo_path = db.Column(db.String(200))
    cover_image_path = db.Column(db.String(200))
    
    # Verification System
    verified = db.Column(db.Boolean, default=False)
    verification_status = db.Column(db.String(20), default='Pending') # Pending, Verified, Rejected
    rejection_reason = db.Column(db.Text)
    
    # Declarations
    declaration_confirmed = db.Column(db.Boolean, default=False)
    consent_for_verification = db.Column(db.Boolean, default=False)
    
    projects = db.relationship('Project', backref='ngo', lazy=True)

# CSR Project
class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo_profile.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False) 
    budget = db.Column(db.Float, nullable=False)
    raised = db.Column(db.Float, default=0.0)
    location = db.Column(db.String(100))
    status = db.Column(db.String(20), default='Active') 
    description = db.Column(db.Text)
    image = db.Column(db.String(200))
    
    donations = db.relationship('Donation', backref='project', lazy=True)
    updates = db.relationship('ProjectUpdate', backref='project', lazy=True)

# Donation Transaction
class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company_profile.id'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    transaction_id = db.Column(db.String(50)) 
    service_fee = db.Column(db.Float, default=0.0)
    allocation_ref = db.Column(db.String(50))
    report_status = db.Column(db.String(20), default='In Progress')

# Project Update
class ProjectUpdate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    title = db.Column(db.String(100))
    content = db.Column(db.Text)
    image_path = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=datetime.utcnow)

# Individual Donation
class IndividualDonation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id')) # Optional for anonymous
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo_profile.id'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    ngo_name = db.Column(db.String(100))
    amount = db.Column(db.Float, default=0.0)
    city = db.Column(db.String(50), nullable=False)
    type = db.Column(db.String(20), nullable=False) 
    status = db.Column(db.String(20), default='Pending') 
    date = db.Column(db.DateTime, default=datetime.utcnow)

# NGO Rating System
class NGORating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('ngo_profile.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False) # 1 to 5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', backref='given_ratings')
    ngo = db.relationship('NGOProfile', backref='ratings')

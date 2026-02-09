import os
import secrets
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from models import db, User, CompanyProfile, NGOProfile, Project, Donation, ProjectUpdate, IndividualDonation, IndividualProfile, NGORating
from utils import generate_csr_report

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-CHANGE-IN-PROD' # In a real app, use env var
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///csr.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Initialize Extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Global Shared Data# Global Shared Data
LUCKNOW_NGOS = [
    {
        'name': 'Robin Hood Army Lucknow',
        'location': 'Hazratganj, Lucknow',
        'category': 'Hunger Relief',
        'description': 'A volunteer-based organization that gets surplus food from restaurants to the less fortunate.',
        'image': 'https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?w=800&q=80',
        'lat': 26.8500, 'lng': 80.9500, 'area': 'Hazratganj',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'FCRA', 'CSR']
    },
    {
        'name': 'Goonj Lucknow Center',
        'location': 'Indira Nagar, Lucknow',
        'category': 'Rural Development',
        'description': 'Turning urban discard into a tool for rural development through the "Cloth for Work" initiative.',
        'image': 'https://plus.unsplash.com/premium_photo-1683140538884-07fb31428ca6?w=800&q=80',
        'lat': 26.8833, 'lng': 80.9667, 'area': 'Indira Nagar',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Helping Hands Foundation',
        'location': 'Gomti Nagar, Lucknow',
        'category': 'Education',
        'description': 'Subsidized education and vocational training for underprivileged children and youth.',
        'image': 'https://images.unsplash.com/photo-1497633762265-9d179a990aa6?w=800&q=80',
        'lat': 26.8667, 'lng': 81.0117, 'area': 'Gomti Nagar',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'FCRA', 'CSR']
    },
    {
        'name': 'Care India (Aliganj)',
        'location': 'Aliganj, Lucknow',
        'category': 'Healthcare',
        'description': 'Focuses on maternal health and sustainable livelihood programs across UP.',
        'image': 'https://images.unsplash.com/photo-1576091160550-217358c7e61e?w=800&q=80',
        'lat': 26.8930, 'lng': 80.9380, 'area': 'Aliganj',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Prithvi Innovations',
        'location': 'Vikas Nagar, Lucknow',
        'category': 'Environment',
        'description': 'Pioneering zero-waste management and environmental awareness in the city.',
        'image': 'https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?w=800&q=80',
        'lat': 26.9000, 'lng': 80.9500, 'area': 'Vikas Nagar',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'FCRA', 'CSR']
    },
    {
        'name': 'Animal Rescue Foundation',
        'location': 'Chinhat, Lucknow',
        'category': 'Animal Welfare',
        'description': 'Providing emergency medical care and shelter for abandoned and injured street animals.',
        'image': 'https://images.unsplash.com/photo-1450778869180-41d0601e046e?w=800&q=80',
        'lat': 26.8890, 'lng': 81.0400, 'area': 'Chinhat',
        'csr_eligible': False,  # Added - Animal welfare may not always be CSR eligible
        'compliance_status': 'Active',
        'verification_badges': ['80G']
    },
    {
        'name': 'Senior Care Home',
        'location': 'Rajajipuram, Lucknow',
        'category': 'Old Age Care',
        'description': 'A dignified living space for senior citizens with full medical and emotional support.',
        'image': 'https://images.unsplash.com/photo-1516733725897-1aa73b87c8e8?w=800&q=80',
        'lat': 26.8300, 'lng': 80.8900, 'area': 'Rajajipuram',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Shakti Women Empowerment',
        'location': 'Chowk, Lucknow',
        'category': 'Women Rights',
        'description': 'Skill centers providing tailoring and computer training to women from marginalized backgrounds.',
        'image': 'https://images.unsplash.com/photo-1573164713714-d95e436ab8d6?w=800&q=80',
        'lat': 26.8600, 'lng': 80.9100, 'area': 'Chowk',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Blind Relief Association',
        'location': 'Mahanagar, Lucknow',
        'category': 'Special Needs',
        'description': 'Braille library and vocational training for visually impaired individuals.',
        'image': 'https://images.unsplash.com/photo-1517048676732-d65bc937f952?w=800&q=80',
        'lat': 26.8750, 'lng': 80.9550, 'area': 'Mahanagar',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Green Earth Initiative',
        'location': 'Jankipuram, Lucknow',
        'category': 'Environment',
        'description': 'Community-led urban forestation and rain water harvesting projects.',
        'image': 'https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?w=800&q=80',
        'lat': 26.9100, 'lng': 80.9400, 'area': 'Jankipuram',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'FCRA', 'CSR']
    },
    {
        'name': 'Youth Sports Collective',
        'location': 'LDA Colony, Lucknow',
        'category': 'Sports',
        'description': 'Training and sponsoring talented young athletes from low-income families.',
        'image': 'https://images.unsplash.com/photo-1526232759583-26f1b1b91931?w=800&q=80',
        'lat': 26.7900, 'lng': 80.9000, 'area': 'LDA Colony',
        'csr_eligible': True,  # Added
        'compliance_status': 'Active',
        'verification_badges': ['80G', 'CSR']
    },
    {
        'name': 'Culture Preservation Society',
        'location': 'Qaiserbagh, Lucknow',
        'category': 'Art & Culture',
        'description': 'Documenting and preserving Lucknowi heritage, crafts, and oral traditions.',
        'image': 'https://images.unsplash.com/photo-1519741497674-611481863552?w=800&q=80',
        'lat': 26.8550, 'lng': 80.9350, 'area': 'Qaiserbagh',
        'csr_eligible': False,  # Added - Art & culture may not always be CSR eligible
        'compliance_status': 'Active',
        'verification_badges': ['80G']
    }
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.password == password: # Plaintext for DEMO purposes
            login_user(user)
            if user.role == 'company':
                return redirect(url_for('company_dashboard'))
            elif user.role == 'ngo':
                return redirect(url_for('ngo_dashboard'))
            else:
                return redirect(url_for('individual_dashboard'))
        flash('Invalid credentials')
    return render_template('auth.html', mode='login')

# ... Existing signup/logout routes ...

@app.route('/individual/dashboard')
@login_required
def individual_dashboard():
    # Fetch real donations for the current user
    donations = IndividualDonation.query.filter_by(user_id=current_user.id).order_by(IndividualDonation.date.desc()).all()
    
    # If no real donations, show demo ones for first-time experience
    if not donations:
        donations = [
            {'id': 1, 'ngo_name': 'Shiksha Jyoti Foundation', 'type': 'Money', 'amount': 5000, 'date': '2024-01-15', 'status': 'Received'},
            {'id': 2, 'ngo_name': 'Green Bharat NGO', 'type': 'Trees', 'amount': 0, 'date': '2023-12-20', 'status': 'Planted'},
            {'id': 3, 'ngo_name': 'Annadaan Foundation', 'type': 'Food', 'amount': 0, 'date': '2023-11-05', 'status': 'Distributed'}
        ]
    return render_template('individual_dashboard.html', donations=donations)

# ... Remaining routes ...

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        role = request.form.get('role')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists')
            return redirect(url_for('signup'))
        
        new_user = User(email=email, password=password, name=name, role=role)
        db.session.add(new_user)
        db.session.commit() # Commit first to get the ID
        
        try:
            if role == 'ngo':
                profile = NGOProfile(user_id=new_user.id, verification_status='Pending', verified=False)
                db.session.add(profile)
                db.session.commit()
                login_user(new_user)
                return redirect(url_for('ngo_onboarding'))
            elif role == 'company':
                obligation_val = request.form.get('obligation')
                obligation = float(obligation_val) if obligation_val else 0.0
                profile = CompanyProfile(user_id=new_user.id, cin_number=request.form.get('cin'), csr_obligation=obligation)
                db.session.add(profile)
            else:
                profile = IndividualProfile(user_id=new_user.id)
                db.session.add(profile)
            
            db.session.commit()
        except Exception as e:
            db.session.delete(new_user)
            db.session.commit()
            flash('Error creating profile: ' + str(e))
            return redirect(url_for('signup'))
        login_user(new_user)
        return redirect(url_for('company_dashboard') if role == 'company' else url_for('individual_dashboard'))
        
    return render_template('auth.html', mode='signup')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- Company Routes ---

@app.route('/company/dashboard')
@login_required
def company_dashboard():
    if current_user.role != 'company': return redirect(url_for('index'))
    donations = Donation.query.filter_by(company_id=current_user.company_profile.id).all()
    
    # Demo Data for Dashboard if empty
    if not donations:
        class DemoProject:
            def __init__(self, title, category, location):
                self.title = title
                self.category = category
                self.location = location
                self.id = 1
        
        class DemoDonation:
            def __init__(self, amount, date, project_title, category, location, id):
                self.amount = amount
                self.date = date
                self.project = DemoProject(project_title, category, location)
                self.id = id
                self.transaction_id = f"TXN-DEMO-{id}"
        
        import datetime
        donations = [
            DemoDonation(500000, datetime.date(2023, 11, 15), "Clean Water Initiative", "Health", "Bihar", 101),
            DemoDonation(250000, datetime.date(2024, 1, 10), "Rural Education Drive", "Education", "Odisha", 102)
        ]

    total_donated = sum(d.amount for d in donations)
    
    # Use real user data if available
    csr_obligation = current_user.company_profile.csr_obligation or 5000000
    remaining_budget = max(0, csr_obligation - total_donated)
    
    return render_template('company_dashboard.html', 
                          donations=donations, 
                          total=total_donated, 
                          obligation=csr_obligation,
                          remaining=remaining_budget)

@app.route('/projects')
@login_required
def project_list():
    # Only show projects from verified NGOs
    projects = Project.query.join(NGOProfile).filter(
        Project.status == 'Active',
        NGOProfile.verification_status == 'Verified'
    ).all()
    
    # Demo Projects if DB is empty
    if not projects:
        projects = [
            {
                'id': 102,
                'title': 'Tech Skills for Youth',
                'category': 'Education',
                'location': 'Bangalore',
                'description': '3-month coding bootcamps for underprivileged youth to boost employability.',
                'budget': 800000,
                'raised': 120000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=800&q=80',
                'ngo': {'user': {'name': 'Shiksha Jyoti Foundation'}}
            },
            {
                'id': 103,
                'title': 'Mobile Health Clinic',
                'category': 'Healthcare',
                'location': 'Uttar Pradesh',
                'description': 'A fully equipped van traveling to remote villages providing free checkups.',
                'budget': 1200000,
                'raised': 950000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1516549655169-df83a0774514?w=800&q=80',
                'ngo': {'user': {'name': 'Arogya Seva Trust'}}
            },
            {
                'id': 104,
                'title': 'Tribal Education Initiative',
                'category': 'Education',
                'location': 'Jharkhand',
                'description': 'Building schools and providing learning materials to tribal communities.',
                'budget': 1500000,
                'raised': 450000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?w=800&q=80',
                'ngo': {'user': {'name': 'Bharat Kalyan Fund'}}
            },
            {
                'id': 105,
                'title': 'Wildlife Sanctuary Support',
                'category': 'Animal Welfare',
                'location': 'Assam',
                'description': 'Protecting endangered species and restoring natural habitats in national parks.',
                'budget': 2000000,
                'raised': 1200000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1557008075-7f2c5efa4cfd?w=800&q=80',
                'ngo': {'user': {'name': 'Nature Guardians'}}
            },
            {
                'id': 107,
                'title': 'Women Startup Incubation',
                'category': 'Gender Equality',
                'location': 'Pune',
                'description': 'Empowering rural women entrepreneurs through training and small grants.',
                'budget': 1000000,
                'raised': 300000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1573164713714-d95e436ab8d6?w=800&q=80',
                'ngo': {'user': {'name': 'Shakti Foundations'}}
            },
            {
                'id': 108,
                'title': 'Mangrove Restoration',
                'category': 'Climate Action',
                'location': 'Sundarbans',
                'description': 'Planting 1 million mangrove saplings to protect coastal communities.',
                'budget': 5000000,
                'raised': 2000000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',
                'ngo': {'user': {'name': 'Coastal Save'}}
            },
            {
                'id': 109,
                'title': 'Smart Village Digitization',
                'category': 'Livelihood',
                'location': 'Gujarat',
                'description': 'Equipping village panchayats with digital tools and high-speed internet.',
                'budget': 3500000,
                'raised': 1500000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=800&q=80',
                'ngo': {'user': {'name': 'Digital India Trust'}}
            },
            {
                'id': 110,
                'title': 'Ancient Temple Restoration',
                'category': 'Heritage',
                'location': 'Hampi',
                'description': 'Preserving architectural integrity of centuries-old monuments.',
                'budget': 4000000,
                'raised': 500000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1519741497674-611481863552?w=800&q=80',
                'ngo': {'user': {'name': 'Heritage Hands'}}
            },
            {
                'id': 112,
                'title': 'Geriatric Care Support',
                'category': 'Healthcare',
                'location': 'Kolkata',
                'description': 'Palliative care and home-help services for abandoned senior citizens.',
                'budget': 1800000,
                'raised': 600000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1516733725897-1aa73b87c8e8?w=800&q=80',
                'ngo': {'user': {'name': 'Vridhashram Sahayata'}}
            },
            {
                'id': 113,
                'title': 'National Cyber Safety Program',
                'category': 'Education',
                'location': 'Online/Schools',
                'description': 'Educational workshops for children to browse the internet safely.',
                'budget': 1500000,
                'raised': 300000,
                'status': 'Active',
                'image': 'https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800&q=80',
                'ngo': {'user': {'name': 'Safe Digital India'}}
            }
        ]
    
    return render_template('project_list.html', projects=projects)

@app.route('/project/<int:id>')
def project_detail(id):
    project = Project.query.get_or_404(id)
    return render_template('project_detail.html', project=project)

@app.route('/allocate-csr/<int:project_id>', methods=['GET', 'POST'])
@login_required
def allocate_csr(project_id):
    if current_user.role != 'company': return redirect(url_for('index'))
    project = Project.query.get_or_404(project_id)
    company = current_user.company_profile
    
    # Calculate obligation remaining
    total_allocated = db.session.query(db.func.sum(Donation.amount)).filter_by(company_id=company.id).scalar() or 0
    remaining_obligation = max(0, company.csr_obligation - total_allocated)

    if request.method == 'POST':
        amount_val = request.form.get('amount')
        if not amount_val:
            flash('Please enter a valid amount')
            return redirect(url_for('allocate_csr', project_id=project_id))
            
        amount = float(amount_val)
        fee = float(request.form.get('service_fee', 0))
        
        # Logic: Record CSR Allocation
        allocation = Donation(
            company_id=company.id,
            project_id=project_id,
            amount=amount,
            service_fee=fee,
            transaction_id="TXN-" + secrets.token_hex(4).upper(),
            allocation_ref="ALC-" + secrets.token_hex(4).upper(),
            report_status='In Progress'
        )
        
        # Update Project
        project.raised += amount
        if project.raised >= project.budget:
            project.status = 'Completed'
            
        db.session.add(allocation)
        db.session.commit()
        
        return render_template('csr_success.html', allocation=allocation, project=project)
        
    return render_template('csr_allocation.html', 
                           project=project, 
                           company=company, 
                           remaining=remaining_obligation)

@app.route('/ngo/onboarding', methods=['GET', 'POST'])
@login_required
def ngo_onboarding():
    if current_user.role != 'ngo': return redirect(url_for('index'))
    profile = current_user.ngo_profile
    if profile.verification_status == 'Verified': return redirect(url_for('ngo_dashboard'))
    
    if request.method == 'POST':
        # Step 1: Basic & Contact Info
        profile.registration_type = request.form.get('reg_type')
        profile.registration_number = request.form.get('reg_num')
        profile.year_of_establishment = request.form.get('est_year')
        profile.city = request.form.get('city')
        profile.state = request.form.get('state')
        profile.focus_areas = request.form.get('focus_area')
        profile.description = request.form.get('description')
        
        profile.contact_person_name = request.form.get('contact_name')
        profile.contact_person_phone = request.form.get('contact_phone')
        profile.official_email = request.form.get('official_email')
        profile.office_address = request.form.get('office_address')
        
        # Compliance Flags
        profile.has_12a = 'has_12a' in request.form
        profile.has_80g = 'has_80g' in request.form
        profile.has_csr1 = 'has_csr1' in request.form
        profile.fcra_status = request.form.get('fcra_status', 'Not Applicable')
        
        # Declarations
        profile.declaration_confirmed = 'declaration_confirmed' in request.form
        profile.consent_for_verification = 'consent_confirmed' in request.form
        
        # Bank Details
        profile.bank_name = request.form.get('bank_name')
        profile.account_holder_name = request.form.get('acc_holder')
        profile.account_number = request.form.get('acc_num')
        profile.ifsc_code = request.form.get('ifsc')
        
        # Handling File Uploads
        upload_map = {
            'cert_12a': 'cert_12a_path',
            'cert_80g': 'cert_80g_path',
            'cert_csr1': 'cert_csr1_path',
            'cert_fcra': 'cert_fcra_path',
            'cheque_copy': 'cancelled_cheque_path',
            'logo': 'logo_path',
            'cover': 'cover_image_path'
        }
        
        for field, model_attr in upload_map.items():
            file = request.files.get(field)
            if file and file.filename:
                # Use a specific folder for each type for better organization
                subfolder = 'logos' if field in ['logo', 'cover'] else 'ngo_docs'
                filename = secure_filename(f"ngo_{profile.id}_{field}_{file.filename}")
                upload_path = os.path.join(app.config['UPLOAD_FOLDER'], subfolder)
                os.makedirs(upload_path, exist_ok=True)
                file.save(os.path.join(upload_path, filename))
                setattr(profile, model_attr, f"{subfolder}/{filename}")
        
        profile.verification_status = 'Pending'
        db.session.commit()
        flash('NGO profile submitted and is now pending verification!')
        return redirect(url_for('ngo_dashboard'))
        
    return render_template('ngo_onboarding.html')

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin': return "Unauthorized", 403
    pending_ngos = NGOProfile.query.filter_by(verification_status='Pending').all()
    return render_template('admin_dashboard.html', pending_ngos=pending_ngos)

@app.route('/admin/verify-ngo/<int:profile_id>', methods=['POST'])
@login_required
def verify_ngo(profile_id):
    if current_user.role != 'admin': return "Unauthorized", 403
    profile = NGOProfile.query.get_or_404(profile_id)
    action = request.form.get('action') # 'approve' or 'reject'
    
    if action == 'approve':
        profile.verification_status = 'Verified'
        profile.verified = True
    else:
        profile.verification_status = 'Rejected'
        profile.verified = False
        profile.rejection_reason = request.form.get('reason')
        
    db.session.commit()
    flash(f'NGO {profile.user.name} {action}ed!')
    return redirect(url_for('admin_dashboard'))

@app.route('/donate/<int:project_id>', methods=['POST'])
@login_required
def donate(project_id):
    # This route is now a legacy bridge to ensure old buttons don't break,
    # but redirects to the structured flow.
    return redirect(url_for('allocate_csr', project_id=project_id))

@app.route('/report/<int:donation_id>')
@login_required
def download_csr_report_file(donation_id):
    donation = Donation.query.get(donation_id)
    
    # If not in DB, it might be a demo donation from the dashboard's hardcoded list
    if not donation:
        if donation_id in [101, 102, 103, 104, 105]:
            return redirect(url_for('sample_report'))
        return "Report Not Found", 404
        
    # PERMISSIVE CHECK FOR DEMO: Allow access if it's a demo ID or has demo transaction prefix
    # EXCEPT for demo transactions which are shared for preview purposes
    is_demo = (donation_id in [101, 102]) or (donation.transaction_id and "DEMO" in donation.transaction_id.upper())
    
    if not is_demo:
        if current_user.role != 'company':
            return "Unauthorized: Company access only", 403
        if not current_user.company_profile or donation.company_id != current_user.company_profile.id:
            return "Unauthorized: This report belongs to another entity", 403
    
    filename = f"report_{donation.transaction_id}.pdf"
    path = os.path.join(app.config['UPLOAD_FOLDER'], 'reports', filename)
    generate_csr_report(donation, path)
    
    return send_file(path, as_attachment=True)

@app.route('/certificate/view/<int:donation_id>')
@login_required
def view_certificate(donation_id):
    # In a real app, fetch from DB. For demo, we mock based on ID if not in DB.
    # We'll use a class to mimic a db object for the template
    class MockDonation:
        def __init__(self, id, amount, date, ngo, txn):
            self.id = id
            self.amount = amount
            self.date = date
            self.ngo_name = ngo
            self.transaction_id = txn
            self.project_category = 'Education & Social Welfare'
            self.donor_name = current_user.name
            
    # Try to find real donation first (Company CSR)
    real_donation = Donation.query.get(donation_id)
    if real_donation:
        # Adapt for template
        data = MockDonation(real_donation.id, real_donation.amount, real_donation.date, 
                           real_donation.project.ngo.user.name, real_donation.transaction_id)
        return render_template('certificate.html', donation=data)

    # Try to find real individual donation
    ind_donation = IndividualDonation.query.get(donation_id)
    if ind_donation:
        data = MockDonation(ind_donation.id, ind_donation.amount, ind_donation.date.strftime('%Y-%m-%d'), 
                           ind_donation.ngo_name, f"TXN-{ind_donation.id}-IND")
        return render_template('certificate.html', donation=data)

    # Fallback for Individual Demo Donations
    # hardcoded demo data matching dashboard
    demo_data = {
        1: MockDonation(1, 5000, '2024-01-15', 'Shiksha Jyoti Foundation', 'TXN-8821-IND'),
        2: MockDonation(2, 2000, '2023-12-20', 'Green Bharat NGO', 'TXN-9923-IND')
    }
    
    return render_template('certificate.html', donation=demo_data.get(donation_id, demo_data[1]))

# --- NGO Routes ---

@app.route('/ngo/dashboard')
@login_required
def ngo_dashboard():
    if current_user.role != 'ngo': return redirect(url_for('index'))
    
    # Demo Data for Dashboard
    recent_donations = [
        {'donor': 'Acme Corp', 'type': 'CSR Fund', 'amount': '₹5,00,000', 'date': '2024-01-20', 'project': 'Solar Lamps'},
        {'donor': 'Individual Donor', 'type': 'Money', 'amount': '₹2,000', 'date': '2024-01-22', 'project': 'General Fund'},
        {'donor': 'Tech Solutions Ltd', 'type': 'CSR Fund', 'amount': '₹12,50,000', 'date': '2024-01-18', 'project': 'Skill Center'}
    ]
    
    impact_updates = [
        {'title': 'Solar Installation Complete', 'date': '2 Days ago', 'views': 120},
        {'title': 'Q3 Impact Report Draft', 'date': '1 Week ago', 'views': 45}
    ]
    
    return render_template('ngo_dashboard.html', donations=recent_donations, updates=impact_updates)

@app.route('/ngo/create_project', methods=['GET', 'POST'])
@login_required
def create_project():
    if current_user.role != 'ngo': return redirect(url_for('index'))
    if request.method == 'POST':
        image = request.files.get('image')
        image_path = None
        if image:
            filename = secure_filename(image.filename)
            upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'projects')
            os.makedirs(upload_path, exist_ok=True)
            image.save(os.path.join(upload_path, filename))
            # Store web-accessible path
            image_path = f"/static/uploads/projects/{filename}"
            
        project = Project(
            ngo_id=current_user.ngo_profile.id,
            title=request.form.get('title'),
            category=request.form.get('category'),
            budget=float(request.form.get('budget')),
            location=request.form.get('location'),
            description=request.form.get('description'),
            image=image_path
        )
        db.session.add(project)
        db.session.commit()
        return redirect(url_for('ngo_dashboard'))
    return render_template('create_project.html') # Need to create this or reuse form

@app.route('/ngo/update/<int:project_id>', methods=['POST'])
@login_required
def add_update(project_id):
    project = Project.query.get_or_404(project_id)
    if project.ngo_id != current_user.ngo_profile.id: return "Unauthorized", 403
    
    image = request.files.get('image')
    image_path = None
    if image:
        filename = secure_filename(image.filename)
        # Ensure upload folder exists
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], 'updates')
        os.makedirs(upload_path, exist_ok=True)
        image.save(os.path.join(upload_path, filename))
        image_path = f"updates/{filename}"

    update = ProjectUpdate(
        project_id=project_id,
        title=request.form.get('title'),
        content=request.form.get('content'),
        image_path=image_path
    )
    db.session.add(update)
    db.session.commit()
    flash('Update Posted!')
    return redirect(url_for('project_detail', id=project_id))

# --- Individual Routes ---

@app.route('/api/donate/individual', methods=['POST'])
def api_individual_donate():
    data = request.json
    try:
        amount = float(data.get('amount', 0))
        project_id = data.get('project_id')
        
        # If project_id is provided, update the project's raised amount
        ngo_id = None
        if project_id:
            project = Project.query.get(project_id)
            if project:
                project.raised += amount
                ngo_id = project.ngo_id
        
        if not ngo_id and data.get('ngo_name'):
            ngo_p = NGOProfile.query.join(User).filter(User.name == data.get('ngo_name')).first()
            if ngo_p: ngo_id = ngo_p.id

        donation = IndividualDonation(
            user_id=current_user.id if current_user.is_authenticated else None,
            ngo_id=ngo_id,
            name=data.get('name', 'Anonymous'),
            ngo_name=data.get('ngo_name'),
            amount=amount,
            city=data.get('city', 'Unknown'),
            type=data.get('type', 'Money'),
            status='Received' if data.get('type') == 'Money' else 'Pending'
        )
        db.session.add(donation)
        db.session.commit()
        return {"success": True, "donation_id": donation.id}
    except Exception as e:
        return {"success": False, "error": str(e)}, 400

@app.route('/individual', methods=['GET', 'POST'])
def individual_donate():
    if request.method == 'POST':
        ngo_name = request.form.get('ngo_name')
        ngo_p = NGOProfile.query.join(User).filter(User.name == ngo_name).first()
        donation = IndividualDonation(
            user_id=current_user.id if current_user.is_authenticated else None,
            ngo_id=ngo_p.id if ngo_p else None,
            name=request.form.get('name'),
            ngo_name=ngo_name,
            amount=float(request.form.get('amount', 0)),
            city=request.form.get('city'),
            type=request.form.get('type'),
            status='Received'
        )
        db.session.add(donation)
        db.session.commit()
        return render_template('individual.html', success=True)
    return render_template('individual.html')

@app.route('/rate-ngo', methods=['POST'])
@login_required
def rate_ngo():
    ngo_id = request.form.get('ngo_id')
    rating_val = request.form.get('rating')
    comment = request.form.get('comment')
    
    if not ngo_id or not rating_val:
        flash('Invalid rating submission')
        return redirect(request.referrer or url_for('ngo_list'))
    
    # Check if user has donated to this NGO
    has_donated = False
    if current_user.role == 'company':
        # Check if donated to any project of this NGO
        donation = Donation.query.join(Project).filter(
            Donation.company_id == current_user.company_profile.id,
            Project.ngo_id == ngo_id
        ).first()
        if donation: has_donated = True
    elif current_user.role == 'individual':
        donation = IndividualDonation.query.filter_by(
            user_id=current_user.id,
            ngo_id=ngo_id
        ).first()
        if donation: has_donated = True
    
    if not has_donated:
        flash('Only donors can rate an NGO. Support their mission first!')
        return redirect(request.referrer or url_for('ngo_list'))
    
    # Check if already rated
    from models import NGORating
    existing = NGORating.query.filter_by(user_id=current_user.id, ngo_id=ngo_id).first()
    if existing:
        existing.rating = int(rating_val)
        existing.comment = comment
        flash('Rating Updated!')
    else:
        new_rating = NGORating(
            user_id=current_user.id,
            ngo_id=ngo_id,
            rating=int(rating_val),
            comment=comment
        )
        db.session.add(new_rating)
        flash('Thank you for your rating!')
    
    db.session.commit()
    return redirect(request.referrer or url_for('ngo_list'))

# --- Demo Routes ---

@app.route('/ngos')
def ngo_list():
    # Fetch all verified NGOs from DB
    db_ngos = NGOProfile.query.filter_by(verification_status='Verified').all()
    
    formatted_ngos = []
    from models import NGORating
    for ngo in db_ngos:
        ratings = NGORating.query.filter_by(ngo_id=ngo.id).all()
        avg_rating = sum(r.rating for r in ratings) / len(ratings) if ratings else 0.0
        
        formatted_ngos.append({
            'id': ngo.id,
            'name': ngo.user.name,
            'location': f"{ngo.city}, {ngo.state}",
            'category': ngo.focus_areas,
            'description': ngo.description,
            'image': ngo.logo_path or 'https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?w=800&q=80',
            'lat': 26.8467, 'lng': 80.9462,
            'area': ngo.city or 'Lucknow',
            'csr_eligible': ngo.has_csr1,
            'compliance_status': 'Active' if ngo.verified else 'Pending',
            'verification_badges': [b for b, v in [('80G', ngo.has_80g), ('CSR', ngo.has_csr1), ('12A', ngo.has_12a)] if v],
            'rating': avg_rating,
            'total_ratings': len(ratings)
        })
    
    existing_names = [n['name'] for n in formatted_ngos]
    for mock_ngo in LUCKNOW_NGOS:
        if mock_ngo['name'] not in existing_names:
            mock_ngo['rating'] = 4.5
            mock_ngo['total_ratings'] = 12
            formatted_ngos.append(mock_ngo)
            
    return render_template('ngo_list.html', ngos=formatted_ngos)

@app.route('/donate-now')
def general_donate():
    selected_ngo = request.args.get('ngo_name')
    project_id = request.args.get('project_id')
    
    db_ngos = NGOProfile.query.filter_by(verification_status='Verified').all()
    formatted_ngos = []
    from models import NGORating
    for ngo in db_ngos:
        ratings = NGORating.query.filter_by(ngo_id=ngo.id).all()
        avg_rating = sum(r.rating for r in ratings) / len(ratings) if ratings else 0.0
        formatted_ngos.append({
            'id': ngo.id,
            'name': ngo.user.name,
            'location': f"{ngo.city}, {ngo.state}",
            'category': ngo.focus_areas,
            'description': ngo.description,
            'image': ngo.logo_path or 'https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?w=800&q=80',
            'lat': 26.8467, 'lng': 80.9462,
            'area': ngo.city or 'Lucknow',
            'csr_eligible': ngo.has_csr1,
            'compliance_status': 'Active' if ngo.verified else 'Pending',
            'verification_badges': [b for b, v in [('80G', ngo.has_80g), ('CSR', ngo.has_csr1), ('12A', ngo.has_12a)] if v],
            'rating': avg_rating,
            'total_ratings': len(ratings)
        })
    
    existing_names = [n['name'] for n in formatted_ngos]
    for mock_ngo in LUCKNOW_NGOS:
        if mock_ngo['name'] not in existing_names:
            mock_ngo['rating'] = 4.5
            mock_ngo['total_ratings'] = 12
            formatted_ngos.append(mock_ngo)
            
    return render_template('general_donate.html', ngos=formatted_ngos, selected_ngo=selected_ngo, project_id=project_id)

# --- Profile Routes ---

@app.route('/profile')
@login_required
def profile():
    if current_user.role == 'company':
        return redirect(url_for('company_profile'))
    elif current_user.role == 'ngo':
        return redirect(url_for('ngo_profile'))
    else:
        return redirect(url_for('individual_profile'))

@app.route('/profile/individual', methods=['GET', 'POST'])
@login_required
def individual_profile():
    if current_user.role != 'individual': return redirect(url_for('profile'))
    profile = current_user.individual_profile
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        profile.phone = request.form.get('phone')
        profile.city = request.form.get('city')
        profile.address = request.form.get('address')
        profile.donation_preferences = request.form.get('preferences')
        db.session.commit()
        flash('Profile Updated!')
        return redirect(url_for('individual_profile'))
    return render_template('profiles/individual.html', profile=profile)

@app.route('/profile/company', methods=['GET', 'POST'])
@login_required
def company_profile():
    if current_user.role != 'company': return redirect(url_for('profile'))
    profile = current_user.company_profile
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        profile.cin_number = request.form.get('cin')
        profile.registered_address = request.form.get('address')
        profile.contact_person_name = request.form.get('contact_name')
        profile.contact_person_email = request.form.get('contact_email')
        profile.contact_person_phone = request.form.get('contact_phone')
        profile.csr_obligation = float(request.form.get('obligation', 0))
        profile.authorized_signatory = request.form.get('signatory')
        db.session.commit()
        flash('Company Profile Updated!')
        return redirect(url_for('company_profile'))
    return render_template('profiles/company.html', profile=profile)

@app.route('/profile/ngo', methods=['GET', 'POST'])
@login_required
def ngo_profile():
    if current_user.role != 'ngo': return redirect(url_for('profile'))
    profile = current_user.ngo_profile
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        profile.registration_type = request.form.get('reg_type')
        profile.registration_number = request.form.get('reg_num')
        profile.city = request.form.get('city')
        profile.state = request.form.get('state')
        profile.focus_areas = request.form.get('focus')
        profile.description = request.form.get('description')
        
        profile.contact_person_name = request.form.get('contact_name')
        profile.contact_person_phone = request.form.get('contact_phone')
        profile.official_email = request.form.get('official_email')
        profile.year_of_establishment = request.form.get('est_year')
        profile.office_address = request.form.get('office_address')
        
        # Compliance
        profile.has_12a = 'has_12a' in request.form
        profile.has_80g = 'has_80g' in request.form
        profile.has_csr1 = 'has_csr1' in request.form
        profile.fcra_status = request.form.get('fcra_status')
        
        # Bank
        profile.bank_name = request.form.get('bank_name')
        profile.ifsc_code = request.form.get('ifsc')
        profile.account_number = request.form.get('acc_num')
        
        db.session.commit()
        flash('NGO Profile Updated Successfully!')
        return redirect(url_for('ngo_profile'))
    return render_template('profiles/ngo.html', profile=profile)

@app.route('/sample-report')
def sample_report():
    # Generate a simple sample report PDF
    file_path = os.path.join(app.root_path, 'sample_csr_report.pdf')
    sample_data = {
        'company_name': 'Impact Bridge Demo Corp',
        'cin': 'U74140UP2024PTC123456',
        'project_title': 'Tech Skills for Youth',
        'ngo_name': 'Green Earth Foundation',
        'category': 'Education',
        'location': 'Lucknow',
        'amount': 500000,
        'txn_id': 'TXN-DEMO-999',
        'date': '2024-01-25'
    }
    generate_csr_report(sample_data, file_path)
    return send_file(file_path, as_attachment=False)

def seed_data():
    with app.app_context():
        # NGO
        ngo_user = User.query.filter_by(email='ngo@demo.com').first()
        if not ngo_user:
            ngo_user = User(email='ngo@demo.com', password='password', name='Green Earth Foundation', role='ngo')
            db.session.add(ngo_user)
            db.session.commit()
        
        ngo_profile = NGOProfile.query.filter_by(user_id=ngo_user.id).first()
        if not ngo_profile:
            ngo_profile = NGOProfile(user_id=ngo_user.id, verified=True, verification_status='Verified', 
                                    registration_type='Trust', registration_number='TRUST/123/2024',
                                    has_12a=True, has_80g=True, has_csr1=True,
                                    description='A leading environmental NGO.')
            db.session.add(ngo_profile)
            db.session.commit()
        
        # Company
        comp_user = User.query.filter_by(email='comp@demo.com').first()
        if not comp_user:
            comp_user = User(email='comp@demo.com', password='password', name='Acme CSR Corp', role='company')
            db.session.add(comp_user)
            db.session.commit()
        
        comp_profile = CompanyProfile.query.filter_by(user_id=comp_user.id).first()
        if not comp_profile:
            comp_profile = CompanyProfile(user_id=comp_user.id, cin_number='U74140UP2024PTC123456', csr_obligation=5000000)
            db.session.add(comp_profile)
            db.session.commit()

        # Admin
        admin_user = User.query.filter_by(email='admin@demo.com').first()
        if not admin_user:
            admin_user = User(email='admin@demo.com', password='password', name='System Admin', role='admin')
            db.session.add(admin_user)
            db.session.commit()

        # Final Directory Cleanup: Explicitly delete projects removed from requirements
        # Must delete dependent donations first to satisfy foreign key constraints
        for pid_to_remove in [101, 106, 111]:
            # Delete donations referencing this project
            Donation.query.filter_by(project_id=pid_to_remove).delete()
            
            p_rem = db.session.get(Project, pid_to_remove)
            if p_rem:
                db.session.delete(p_rem)
        db.session.commit()

        # Projects
        p_data = [
            (102, 'Tech Skills for Youth', 'Education', 800000, 120000, 'Bangalore', '3-month coding bootcamps for underprivileged youth.', 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=800&q=80'),
            (103, 'Mobile Health Clinic', 'Healthcare', 1200000, 950000, 'Uttar Pradesh', 'Mobile medical van for remote villages.', 'https://images.unsplash.com/photo-1516549655169-df83a0774514?w=800&q=80'),
            (104, 'Tribal Education Initiative', 'Education', 1500000, 450000, 'Jharkhand', 'Building schools for tribal communities.', 'https://images.unsplash.com/photo-1488521787991-ed7bbaae773c?w=800&q=80'),
            (105, 'Wildlife Sanctuary Support', 'Animal Welfare', 2000000, 1200000, 'Assam', 'Species and habitat restoration.', 'https://images.unsplash.com/photo-1557008075-7f2c5efa4cfd?w=800&q=80'),
            (107, 'Women Startup Incubation', 'Gender Equality', 1000000, 300000, 'Pune', 'Empowering rural entrepreneurs.', 'https://images.unsplash.com/photo-1573164713714-d95e436ab8d6?w=800&q=80'),
            (108, 'Mangrove Restoration', 'Climate Action', 5000000, 2000000, 'Sundarbans', 'Planting 1M mangrove saplings.', 'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80'),
            (109, 'Smart Village Digitization', 'Livelihood', 3500000, 1500000, 'Gujarat', 'Digital tools for panchayats.', 'https://images.unsplash.com/photo-1531482615713-2afd69097998?w=800&q=80'),
            (110, 'Ancient Temple Restoration', 'Heritage', 4000000, 500000, 'Hampi', ' Architectural monument preservation.', 'https://images.unsplash.com/photo-1519741497674-611481863552?w=800&q=80'),
            (112, 'Geriatric Care Support', 'Healthcare', 1800000, 600000, 'Kolkata', 'Care for abandoned senior citizens.', 'https://images.unsplash.com/photo-1516733725897-1aa73b87c8e8?w=800&q=80'),
            (113, 'National Cyber Safety Program', 'Education', 1500000, 300000, 'Online', 'Child internet safety workshops.', 'https://images.unsplash.com/photo-1550751827-4bd374c3f58b?w=800&q=80')
        ]
        
        for pid, title, cat, bud, rai, loc, desc, img in p_data:
            proj = db.session.get(Project, pid)
            if not proj:
                proj = Project(id=pid, ngo_id=ngo_profile.id, title=title, category=cat, budget=bud, raised=rai, location=loc, description=desc, image=img)
                db.session.add(proj)
            else:
                proj.title = title
                proj.image = img
        
        # Donation (Update ID to 102 as 101 is gone)
        d1 = db.session.get(Donation, 101) # Keep tracking ID 101 for the physical report demo
        if not d1:
            d1 = Donation(id=101, company_id=comp_profile.id, project_id=102, amount=50000, transaction_id='TXN-DEMO-101', allocation_ref='ALC-DEMO-101', report_status='In Progress')
            db.session.add(d1)
        else:
            d1.transaction_id = 'TXN-DEMO-101' # Ensure it's marked as demo for existing DBs
        
        db.session.commit()

# --- Start App ---

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True, port=5000)

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
import os

app = Flask(__name__, template_folder='app/templates', static_folder='app/static')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'hospital-management-secret-key-2024')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///hospital.db')
if app.config['SQLALCHEMY_DATABASE_URI'].startswith('postgres://'):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace('postgres://', 'postgresql://', 1)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='staff')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    blood_type = db.Column(db.String(5))
    patient_type = db.Column(db.String(10), nullable=False, default='OPD')
    emergency_contact = db.Column(db.String(100))
    medical_history = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    phone = db.Column(db.String(20), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(50), unique=True, nullable=False)
    experience_years = db.Column(db.Integer)
    consultation_fee = db.Column(db.Float, nullable=False)
    available_days = db.Column(db.String(100))
    available_hours = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    appointment_date = db.Column(db.Date, nullable=False)
    appointment_time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), default='scheduled')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='appointments')
    doctor = db.relationship('Doctor', backref='appointments')

class MedicalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor.id'), nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    treatment = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    visit_date = db.Column(db.Date, nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='medical_records')
    doctor = db.relationship('Doctor', backref='medical_records')

class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    manufacturer = db.Column(db.String(100))
    stock_quantity = db.Column(db.Integer, nullable=False, default=0)
    unit_price = db.Column(db.Float, nullable=False)
    expiry_date = db.Column(db.Date)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'))
    total_amount = db.Column(db.Float, nullable=False)
    paid_amount = db.Column(db.Float, default=0)
    payment_status = db.Column(db.String(20), default='pending')
    bill_date = db.Column(db.Date, nullable=False)
    due_date = db.Column(db.Date, nullable=False)
    items = db.Column(db.Text)  # JSON string of bill items
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='bills')
    appointment = db.relationship('Appointment', backref='bills')

class Bed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bed_number = db.Column(db.String(20), unique=True, nullable=False)
    ward = db.Column(db.String(50), nullable=False)
    bed_type = db.Column(db.String(30), nullable=False)
    status = db.Column(db.String(20), default='available')
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=True)
    admission_date = db.Column(db.Date, nullable=True)
    discharge_date = db.Column(db.Date, nullable=True)
    daily_rate = db.Column(db.Float, nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='bed_assignments')

class PatientFile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    lmp = db.Column(db.String(50))
    edd = db.Column(db.String(50))
    risk_factor = db.Column(db.Text)
    g1 = db.Column(db.String(50))
    g2 = db.Column(db.String(50))
    g3 = db.Column(db.String(50))
    hb = db.Column(db.String(50))
    bld_group = db.Column(db.String(50))
    hiv = db.Column(db.String(50))
    hbsag = db.Column(db.String(50))
    bsl = db.Column(db.String(50))
    urine = db.Column(db.String(50))
    usg = db.Column(db.String(50))
    vdrl = db.Column(db.String(50))
    inj_tt_1 = db.Column(db.String(50))
    inj_tt_2 = db.Column(db.String(50))
    tsh = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='patient_file')

class AntenatalRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient.id'), nullable=False)
    record_date = db.Column(db.Date, nullable=False)
    complaints = db.Column(db.String(200))
    weight = db.Column(db.String(50))
    bp = db.Column(db.String(50))
    pa_pv = db.Column(db.String(100))
    presentation = db.Column(db.String(100))
    fhs = db.Column(db.String(50))
    treatment_advice = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    patient = db.relationship('Patient', backref='antenatal_records')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.context_processor
def inject_now():
    return {'now': datetime.now()}

@app.template_filter('currency')
def currency_filter(amount):
    return f"₹{amount:,.2f}"

# Routes
@app.route('/', methods=['GET', 'POST'])
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    stats = {
        'total_patients': Patient.query.count(),
        'total_doctors': Doctor.query.count(),
        'total_appointments': Appointment.query.count(),
        'pending_bills': Bill.query.filter_by(payment_status='pending').count(),
        'today_appointments': Appointment.query.filter_by(appointment_date=date.today()).count(),
        'occupied_beds': Bed.query.filter_by(status='occupied').count(),
        'available_beds': Bed.query.filter_by(status='available').count()
    }
    recent_appointments = Appointment.query.order_by(Appointment.created_at.desc()).limit(5).all()
    return render_template('dashboard.html', stats=stats, recent_appointments=recent_appointments)

# Patient Routes
@app.route('/patients')
@login_required
def patients():
    page = request.args.get('page', 1, type=int)
    patients = Patient.query.paginate(page=page, per_page=10, error_out=False)
    return render_template('patients.html', patients=patients)

@app.route('/patients/add', methods=['GET', 'POST'])
@login_required
def add_patient():
    if request.method == 'POST':
        patient = Patient(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form['email'].strip() if request.form['email'].strip() else None,
            phone=request.form['phone'],
            address=request.form['address'],
            date_of_birth=datetime.strptime(request.form['date_of_birth'], '%Y-%m-%d').date(),
            gender=request.form['gender'],
            blood_type=request.form.get('blood_type'),
            patient_type='OPD',
            emergency_contact=request.form.get('emergency_contact'),
            medical_history=request.form.get('medical_history')
        )
        db.session.add(patient)
        db.session.commit()
        flash('Patient added successfully!')
        return redirect(url_for('patients'))
    return render_template('add_patient.html')

@app.route('/patients/toggle-ipd/<int:id>', methods=['POST'])
@login_required
def toggle_patient_ipd(id):
    patient = Patient.query.get_or_404(id)
    patient.patient_type = 'IPD' if patient.patient_type == 'OPD' else 'OPD'
    db.session.commit()
    flash(f'Patient type changed to {patient.patient_type}')
    return redirect(url_for('patient_detail', id=id))

@app.route('/patients/file/<int:id>', methods=['GET', 'POST'])
@login_required
def patient_file(id):
    patient = Patient.query.get_or_404(id)
    patient_file_data = PatientFile.query.filter_by(patient_id=id).first()
    
    if request.method == 'POST':
        if 'antenatal_record' in request.form:
            # Add antenatal record
            antenatal_record = AntenatalRecord(
                patient_id=id,
                record_date=datetime.strptime(request.form['record_date'], '%Y-%m-%d').date(),
                complaints=request.form.get('complaints'),
                weight=request.form.get('weight'),
                bp=request.form.get('bp'),
                pa_pv=request.form.get('pa_pv'),
                presentation=request.form.get('presentation'),
                fhs=request.form.get('fhs'),
                treatment_advice=request.form.get('treatment_advice')
            )
            db.session.add(antenatal_record)
            db.session.commit()
            flash('Antenatal record added successfully!')
            return redirect(url_for('patient_file', id=id))
        else:
            # Update patient file data
            if patient_file_data:
                # Update existing record
                patient_file_data.lmp = request.form.get('lmp')
                patient_file_data.edd = request.form.get('edd')
                patient_file_data.risk_factor = request.form.get('risk_factor')
                patient_file_data.g1 = request.form.get('g1')
                patient_file_data.g2 = request.form.get('g2')
                patient_file_data.g3 = request.form.get('g3')
                patient_file_data.hb = request.form.get('hb')
                patient_file_data.bld_group = request.form.get('bld_group')
                patient_file_data.hiv = request.form.get('hiv')
                patient_file_data.hbsag = request.form.get('hbsag')
                patient_file_data.bsl = request.form.get('bsl')
                patient_file_data.urine = request.form.get('urine')
                patient_file_data.usg = request.form.get('usg')
                patient_file_data.vdrl = request.form.get('vdrl')
                patient_file_data.inj_tt_1 = request.form.get('inj_tt_1')
                patient_file_data.inj_tt_2 = request.form.get('inj_tt_2')
                patient_file_data.tsh = request.form.get('tsh')
            else:
                # Create new record
                patient_file_data = PatientFile(
                    patient_id=id,
                    lmp=request.form.get('lmp'),
                    edd=request.form.get('edd'),
                    risk_factor=request.form.get('risk_factor'),
                    g1=request.form.get('g1'),
                    g2=request.form.get('g2'),
                    g3=request.form.get('g3'),
                    hb=request.form.get('hb'),
                    bld_group=request.form.get('bld_group'),
                    hiv=request.form.get('hiv'),
                    hbsag=request.form.get('hbsag'),
                    bsl=request.form.get('bsl'),
                    urine=request.form.get('urine'),
                    usg=request.form.get('usg'),
                    vdrl=request.form.get('vdrl'),
                    inj_tt_1=request.form.get('inj_tt_1'),
                    inj_tt_2=request.form.get('inj_tt_2'),
                    tsh=request.form.get('tsh')
                )
                db.session.add(patient_file_data)
            
            db.session.commit()
            flash('Patient file updated successfully!')
            return redirect(url_for('patient_file', id=id))
    
    medical_records = MedicalRecord.query.filter_by(patient_id=id).order_by(MedicalRecord.visit_date.desc()).all()
    antenatal_records = AntenatalRecord.query.filter_by(patient_id=id).order_by(AntenatalRecord.record_date.desc()).all()
    return render_template('patient_file.html', patient=patient, medical_records=medical_records, patient_file=patient_file_data, antenatal_records=antenatal_records)

@app.route('/patients/<int:id>', methods=['GET', 'POST'])
@login_required
def patient_detail(id):
    patient = Patient.query.get_or_404(id)
    
    if request.method == 'POST':
        if 'edit_record_id' in request.form:
            # Edit existing record
            record = MedicalRecord.query.get_or_404(int(request.form['edit_record_id']))
            record.doctor_id = int(request.form['doctor_id'])
            record.diagnosis = request.form['diagnosis']
            record.treatment = request.form['treatment']
            record.prescription = request.form.get('prescription')
            record.visit_date = datetime.strptime(request.form['visit_date'], '%Y-%m-%d').date()
            record.notes = request.form.get('notes')
            db.session.commit()
            flash('Medical record updated successfully!')
        else:
            # Add new record
            record = MedicalRecord(
                patient_id=id,
                doctor_id=int(request.form['doctor_id']),
                diagnosis=request.form['diagnosis'],
                treatment=request.form['treatment'],
                prescription=request.form.get('prescription'),
                visit_date=datetime.strptime(request.form['visit_date'], '%Y-%m-%d').date(),
                notes=request.form.get('notes')
            )
            db.session.add(record)
            db.session.commit()
            flash('Medical record added successfully!')
        return redirect(url_for('patient_detail', id=id))
    
    appointments = Appointment.query.filter_by(patient_id=id).order_by(Appointment.appointment_date.desc()).all()
    medical_records = MedicalRecord.query.filter_by(patient_id=id).order_by(MedicalRecord.visit_date.desc()).all()
    bills = Bill.query.filter_by(patient_id=id).order_by(Bill.bill_date.desc()).all()
    doctors = Doctor.query.all()
    
    # Convert medical records to JSON serializable format
    records_json = [{
        'id': r.id,
        'visit_date': r.visit_date.strftime('%Y-%m-%d'),
        'prescription': r.prescription,
        'doctor': {
            'first_name': r.doctor.first_name,
            'last_name': r.doctor.last_name,
            'specialization': r.doctor.specialization
        }
    } for r in medical_records]
    
    return render_template('patient_detail.html', patient=patient, appointments=appointments, 
                         medical_records=medical_records, bills=bills, doctors=doctors, records_json=records_json)

# Doctor Routes
@app.route('/doctors')
@login_required
def doctors():
    doctors = Doctor.query.all()
    return render_template('doctors.html', doctors=doctors)

@app.route('/doctors/add', methods=['GET', 'POST'])
@login_required
def add_doctor():
    if request.method == 'POST':
        doctor = Doctor(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form['email'].strip() if request.form['email'].strip() else None,
            phone=request.form['phone'],
            specialization=request.form['specialization'],
            license_number=request.form['license_number'],
            experience_years=int(request.form['experience_years']),
            consultation_fee=float(request.form['consultation_fee']),
            available_days=request.form['available_days'],
            available_hours=request.form['available_hours']
        )
        db.session.add(doctor)
        db.session.commit()
        flash('Doctor added successfully!')
        return redirect(url_for('doctors'))
    return render_template('add_doctor.html')

# Appointment Routes
@app.route('/appointments')
@login_required
def appointments():
    appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
    return render_template('appointments.html', appointments=appointments)

@app.route('/appointments/add', methods=['GET', 'POST'])
@login_required
def add_appointment():
    if request.method == 'POST':
        appointment = Appointment(
            patient_id=int(request.form['patient_id']),
            doctor_id=int(request.form['doctor_id']),
            appointment_date=datetime.strptime(request.form['appointment_date'], '%Y-%m-%d').date(),
            appointment_time=datetime.strptime(request.form['appointment_time'], '%H:%M').time(),
            notes=request.form.get('notes')
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment scheduled successfully!')
        return redirect(url_for('appointments'))
    
    patients = Patient.query.all()
    doctors = Doctor.query.all()
    return render_template('add_appointment.html', patients=patients, doctors=doctors)

# Medical Records Routes
@app.route('/medical-records')
@login_required
def medical_records():
    records = MedicalRecord.query.order_by(MedicalRecord.visit_date.desc()).all()
    return render_template('medical_records.html', records=records)

@app.route('/medical-records/add', methods=['GET', 'POST'])
@login_required
def add_medical_record():
    if request.method == 'POST':
        record = MedicalRecord(
            patient_id=int(request.form['patient_id']),
            doctor_id=int(request.form['doctor_id']),
            diagnosis=request.form['diagnosis'],
            treatment=request.form['treatment'],
            prescription=request.form.get('prescription'),
            visit_date=datetime.strptime(request.form['visit_date'], '%Y-%m-%d').date(),
            notes=request.form.get('notes')
        )
        db.session.add(record)
        db.session.commit()
        flash('Medical record added successfully!')
        return redirect(url_for('medical_records'))
    
    patients = Patient.query.all()
    doctors = Doctor.query.all()
    return render_template('add_medical_record.html', patients=patients, doctors=doctors)

# Inventory Routes
@app.route('/inventory')
@login_required
def inventory():
    medicines = Medicine.query.all()
    return render_template('inventory.html', medicines=medicines)

@app.route('/inventory/add', methods=['GET', 'POST'])
@login_required
def add_medicine():
    if request.method == 'POST':
        medicine = Medicine(
            name=request.form['name'],
            category=request.form['category'],
            manufacturer=request.form.get('manufacturer'),
            stock_quantity=int(request.form['stock_quantity']),
            unit_price=float(request.form['unit_price']),
            expiry_date=datetime.strptime(request.form['expiry_date'], '%Y-%m-%d').date() if request.form.get('expiry_date') else None,
            description=request.form.get('description')
        )
        db.session.add(medicine)
        db.session.commit()
        flash('Medicine added successfully!')
        return redirect(url_for('inventory'))
    return render_template('add_medicine.html')

# Billing Routes
@app.route('/billing')
@login_required
def billing():
    bills = Bill.query.order_by(Bill.bill_date.desc()).all()
    return render_template('billing.html', bills=bills)

@app.route('/billing/add', methods=['GET', 'POST'])
@login_required
def add_bill():
    if request.method == 'POST':
        bill = Bill(
            patient_id=int(request.form['patient_id']),
            appointment_id=int(request.form['appointment_id']) if request.form.get('appointment_id') else None,
            total_amount=float(request.form['total_amount']),
            bill_date=datetime.strptime(request.form['bill_date'], '%Y-%m-%d').date(),
            due_date=datetime.strptime(request.form['due_date'], '%Y-%m-%d').date(),
            items=request.form.get('items')
        )
        db.session.add(bill)
        db.session.commit()
        flash('Bill created successfully!')
        return redirect(url_for('billing'))
    
    patients = Patient.query.all()
    appointments = Appointment.query.all()
    return render_template('add_bill.html', patients=patients, appointments=appointments)

# Bed Management Routes
@app.route('/beds')
@login_required
def beds():
    beds = Bed.query.all()
    patients = Patient.query.all()
    return render_template('beds.html', beds=beds, patients=patients)

@app.route('/beds/add', methods=['GET', 'POST'])
@login_required
def add_bed():
    if request.method == 'POST':
        bed = Bed(
            bed_number=request.form['bed_number'],
            ward=request.form['ward'],
            bed_type=request.form['bed_type'],
            daily_rate=float(request.form['daily_rate']),
            notes=request.form.get('notes')
        )
        db.session.add(bed)
        db.session.commit()
        flash('Bed added successfully!')
        return redirect(url_for('beds'))
    return render_template('add_bed.html')

@app.route('/beds/assign/<int:id>', methods=['POST'])
@login_required
def assign_bed(id):
    bed = Bed.query.get_or_404(id)
    bed.patient_id = int(request.form['patient_id'])
    bed.status = 'occupied'
    bed.admission_date = datetime.strptime(request.form['admission_date'], '%Y-%m-%d').date()
    bed.notes = request.form.get('notes')
    db.session.commit()
    flash('Bed assigned successfully!')
    return redirect(url_for('beds'))

@app.route('/beds/discharge/<int:id>', methods=['POST'])
@login_required
def discharge_bed(id):
    bed = Bed.query.get_or_404(id)
    bed.patient_id = None
    bed.status = 'available'
    bed.discharge_date = date.today()
    bed.admission_date = None
    db.session.commit()
    flash('Patient discharged successfully!')
    return redirect(url_for('beds'))

# Admin Routes
@app.route('/admin')
@login_required
def admin():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('dashboard'))
    
    users = User.query.all()
    return render_template('admin.html', users=users)

@app.route('/admin/add-user', methods=['GET', 'POST'])
@login_required
def add_user():
    if current_user.role != 'admin':
        flash('Access denied. Admin privileges required.')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        user = User(
            username=request.form['username'],
            email=request.form['email'],
            password_hash=generate_password_hash(request.form['password']),
            role=request.form['role']
        )
        db.session.add(user)
        db.session.commit()
        flash('User added successfully!')
        return redirect(url_for('admin'))
    return render_template('add_user.html')

# API Routes for AJAX
@app.route('/api/patients')
@login_required
def api_patients():
    patients = Patient.query.all()
    return jsonify([{
        'id': p.id,
        'name': f"{p.first_name} {p.last_name}",
        'email': p.email,
        'phone': p.phone
    } for p in patients])

@app.route('/api/doctors')
@login_required
def api_doctors():
    doctors = Doctor.query.all()
    return jsonify([{
        'id': d.id,
        'name': f"Dr. {d.first_name} {d.last_name}",
        'specialization': d.specialization,
        'fee': d.consultation_fee
    } for d in doctors])

@app.route('/api/medicines')
@login_required
def api_medicines():
    search = request.args.get('search', '')
    medicines = Medicine.query.filter(Medicine.name.ilike(f'{search}%')).order_by(Medicine.name).limit(10).all()
    return jsonify([{
        'id': m.id,
        'name': m.name,
        'category': m.category,
        'stock': m.stock_quantity
    } for m in medicines])

@app.route('/medical-records/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_medical_record(id):
    record = MedicalRecord.query.get_or_404(id)
    if request.method == 'POST':
        record.doctor_id = int(request.form['doctor_id'])
        record.diagnosis = request.form['diagnosis']
        record.treatment = request.form['treatment']
        record.prescription = request.form.get('prescription')
        record.visit_date = datetime.strptime(request.form['visit_date'], '%Y-%m-%d').date()
        record.notes = request.form.get('notes')
        db.session.commit()
        flash('Medical record updated successfully!')
        return redirect(url_for('patient_detail', id=record.patient_id))
    
    doctors = Doctor.query.all()
    return render_template('edit_medical_record.html', record=record, doctors=doctors)

@app.route('/api/medical-record/<int:id>')
@login_required
def api_medical_record(id):
    record = MedicalRecord.query.get_or_404(id)
    return jsonify({
        'id': record.id,
        'doctor_id': record.doctor_id,
        'visit_date': record.visit_date.strftime('%Y-%m-%d'),
        'diagnosis': record.diagnosis,
        'treatment': record.treatment,
        'prescription': record.prescription,
        'notes': record.notes
    })

@app.route('/medical-records/delete/<int:id>', methods=['POST'])
@login_required
def delete_medical_record(id):
    record = MedicalRecord.query.get_or_404(id)
    db.session.delete(record)
    db.session.commit()
    return '', 200

# Initialize database
with app.app_context():
    db.create_all()
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@hospital.com',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
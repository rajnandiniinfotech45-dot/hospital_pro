# Hospital Pro Management System

A comprehensive, fully-functional Hospital Management Software with admin panel built using Flask, SQLAlchemy, and Bootstrap.

## Features

### 🏥 Core Modules
- **Patient Management**: Complete patient registration, medical history, and profile management
- **Doctor Management**: Doctor profiles, specializations, schedules, and consultation fees
- **Appointment System**: Schedule, manage, and track patient appointments
- **Medical Records**: Comprehensive medical record keeping with diagnosis and treatment tracking
- **Inventory Management**: Medicine stock management with expiry tracking
- **Billing System**: Invoice generation, payment tracking, and financial management
- **Admin Panel**: Complete system administration and user management

### 🔐 Security Features
- User authentication and authorization
- Role-based access control (Admin, Doctor, Nurse, Staff)
- Secure password hashing
- Session management

### 📊 Dashboard & Analytics
- Real-time statistics and metrics
- Recent appointments overview
- Quick action buttons
- System status monitoring

### 💻 Technical Features
- Responsive web design (works on desktop, tablet, mobile)
- Modern Bootstrap 5 UI
- AJAX functionality for dynamic content
- Database pagination
- Search and filter capabilities
- Print-friendly layouts

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

### Step 3: Access the System
Open your web browser and navigate to:
```
http://localhost:5000
```

### Default Login Credentials
- **Username**: admin
- **Password**: admin123

## System Architecture

### Database Models
- **User**: System users with role-based access
- **Patient**: Patient information and medical history
- **Doctor**: Doctor profiles and specializations
- **Appointment**: Appointment scheduling and management
- **MedicalRecord**: Patient visit records and treatments
- **Medicine**: Inventory management for medicines
- **Bill**: Billing and payment tracking

### File Structure
```
Hospital Pro Software/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── app/
│   ├── templates/        # HTML templates
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── patients.html
│   │   ├── doctors.html
│   │   ├── appointments.html
│   │   ├── medical_records.html
│   │   ├── inventory.html
│   │   ├── billing.html
│   │   └── admin.html
│   └── static/           # Static files
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── main.js
└── hospital.db          # SQLite database (created automatically)
```

## Usage Guide

### 1. Admin Panel
- Manage system users
- Add doctors, nurses, and staff
- Configure system settings
- Monitor system activity

### 2. Patient Management
- Register new patients
- Update patient information
- View patient medical history
- Track patient appointments and bills

### 3. Doctor Management
- Add doctor profiles
- Set specializations and consultation fees
- Manage doctor schedules
- Track doctor appointments

### 4. Appointment System
- Schedule new appointments
- View appointment calendar
- Update appointment status
- Send appointment reminders

### 5. Medical Records
- Document patient visits
- Record diagnosis and treatment
- Manage prescriptions
- Track medical history

### 6. Inventory Management
- Add medicines to inventory
- Track stock levels
- Monitor expiry dates
- Generate low stock alerts

### 7. Billing System
- Create patient bills
- Track payments
- Generate invoices
- Monitor outstanding balances

## API Endpoints

### Authentication
- `POST /login` - User login
- `GET /logout` - User logout

### Patients
- `GET /patients` - List all patients
- `POST /patients/add` - Add new patient
- `GET /patients/<id>` - View patient details

### Doctors
- `GET /doctors` - List all doctors
- `POST /doctors/add` - Add new doctor

### Appointments
- `GET /appointments` - List all appointments
- `POST /appointments/add` - Schedule appointment

### Medical Records
- `GET /medical-records` - List all records
- `POST /medical-records/add` - Add medical record

### Inventory
- `GET /inventory` - View medicine inventory
- `POST /inventory/add` - Add medicine

### Billing
- `GET /billing` - List all bills
- `POST /billing/add` - Create new bill

### Admin
- `GET /admin` - Admin panel
- `POST /admin/add-user` - Add system user

## Customization

### Adding New Features
1. Create new database models in `app.py`
2. Add corresponding routes and views
3. Create HTML templates in `app/templates/`
4. Update navigation in `base.html`

### Styling
- Modify `app/static/css/style.css` for custom styling
- Update Bootstrap classes in templates
- Add custom JavaScript in `app/static/js/main.js`

### Database Configuration
- Default: SQLite database (`hospital.db`)
- Can be changed to PostgreSQL, MySQL, etc. by updating `SQLALCHEMY_DATABASE_URI`

## Security Considerations

### Production Deployment
1. Change the secret key in `app.py`
2. Use environment variables for sensitive data
3. Enable HTTPS
4. Use a production WSGI server (Gunicorn, uWSGI)
5. Configure proper database security
6. Implement backup strategies

### User Management
- Regular password updates
- Role-based access control
- Session timeout configuration
- Audit logging

## Troubleshooting

### Common Issues
1. **Database not found**: Run the application once to create the database automatically
2. **Permission errors**: Ensure proper file permissions for the database
3. **Port conflicts**: Change the port in `app.run()` if 5000 is occupied
4. **Missing dependencies**: Run `pip install -r requirements.txt`

### Support
For technical support or feature requests, please refer to the documentation or contact the development team.

## License
This Hospital Management System is proprietary software. All rights reserved.

## Version History
- **v1.0.0** - Initial release with core functionality
- Complete patient, doctor, and appointment management
- Inventory and billing systems
- Admin panel and user management
- Responsive web interface

---

**Hospital Pro Management System** - Streamlining healthcare management with modern technology.
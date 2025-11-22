# 🔧 Complete Setup Guide - Smart Voting System

## 📋 Issue Resolution

### Issue 1: "Username, email, or roll number already exists"
**Cause:** Database already has test data or duplicate entries

**Solution:** Reset the database by deleting `voting_system.db` file and restart the application.

### Issue 2: Missing script.js
**Solution:** Created below (optional for basic functionality)

---

## 📁 Complete Project Structure

```
voting_system/
│
├── app.py                          # Main Flask application
├── voting_system.db                # SQLite database (auto-generated)
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
│
├── templates/
│   ├── base.html                   # Base template with navigation
│   ├── index.html                  # Home page
│   ├── register.html               # User registration
│   ├── login.html                  # User login
│   ├── vote.html                   # Voting page
│   ├── results.html                # Results display
│   │
│   └── admin/
│       ├── dashboard.html          # Admin dashboard
│       ├── candidates.html         # Manage candidates
│       └── positions.html          # Manage positions
│
└── static/
    ├── css/
    │   └── style.css              # Custom styles (optional)
    │
    └── js/
        └── script.js              # Custom JavaScript (optional)
```

---

## 🚀 Step-by-Step Installation

### Step 1: Create Project Directory

```bash
# Windows
mkdir voting_system
cd voting_system

# Linux/Mac
mkdir voting_system
cd voting_system
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

Create `requirements.txt`:
```
Flask==3.0.0
Werkzeug==3.0.0
```

Install:
```bash
pip install -r requirements.txt
```

### Step 4: Create Folder Structure

```bash
# Windows PowerShell
New-Item -ItemType Directory -Force -Path templates\admin
New-Item -ItemType Directory -Force -Path static\css
New-Item -ItemType Directory -Force -Path static\js

# Windows CMD
mkdir templates\admin
mkdir static\css
mkdir static\js

# Linux/Mac
mkdir -p templates/admin
mkdir -p static/css
mkdir -p static/js
```

### Step 5: Create app.py

Copy the main application code provided earlier into `app.py`

### Step 6: Create Templates

Copy all HTML templates into their respective folders as shown in the structure above.

### Step 7: Create static/js/script.js

```javascript
// Form Validation
document.addEventListener('DOMContentLoaded', function() {
    // Password strength checker
    const passwordInput = document.getElementById('password');
    if (passwordInput) {
        passwordInput.addEventListener('input', function() {
            const password = this.value;
            let strength = 0;
            
            if (password.length >= 8) strength++;
            if (password.match(/[a-z]+/)) strength++;
            if (password.match(/[A-Z]+/)) strength++;
            if (password.match(/[0-9]+/)) strength++;
            if (password.match(/[$@#&!]+/)) strength++;
            
            let strengthText = '';
            let strengthClass = '';
            
            if (strength < 2) {
                strengthText = 'Weak';
                strengthClass = 'text-danger';
            } else if (strength < 4) {
                strengthText = 'Medium';
                strengthClass = 'text-warning';
            } else {
                strengthText = 'Strong';
                strengthClass = 'text-success';
            }
            
            let strengthIndicator = document.getElementById('password-strength');
            if (!strengthIndicator) {
                strengthIndicator = document.createElement('small');
                strengthIndicator.id = 'password-strength';
                passwordInput.parentNode.appendChild(strengthIndicator);
            }
            strengthIndicator.className = strengthClass;
            strengthIndicator.textContent = 'Password Strength: ' + strengthText;
        });
    }

    // Voting form confirmation
    const votingForm = document.getElementById('votingForm');
    if (votingForm) {
        votingForm.addEventListener('submit', function(e) {
            const radios = votingForm.querySelectorAll('input[type="radio"]');
            const positions = new Set();
            
            radios.forEach(radio => {
                const positionId = radio.name;
                positions.add(positionId);
            });
            
            const checkedRadios = votingForm.querySelectorAll('input[type="radio"]:checked');
            
            if (checkedRadios.length < positions.size) {
                e.preventDefault();
                alert('Please select a candidate for each position before submitting.');
                return false;
            }
        });
    }

    // Candidate card click to select radio
    document.querySelectorAll('.candidate-card').forEach(card => {
        card.addEventListener('click', function() {
            const radio = this.querySelector('input[type="radio"]');
            if (radio) {
                radio.checked = true;
                
                // Remove selected class from siblings
                const parent = this.closest('.row');
                parent.querySelectorAll('.candidate-card').forEach(c => {
                    c.classList.remove('border-success', 'bg-light');
                });
                
                // Add selected class to current card
                this.classList.add('border-success', 'bg-light');
            }
        });
    });

    // Auto-dismiss alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.classList.remove('show');
            setTimeout(() => alert.remove(), 150);
        }, 5000);
    });

    // Confirm delete/reset actions
    document.querySelectorAll('[data-confirm]').forEach(element => {
        element.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // Real-time search for tables
    const searchInput = document.getElementById('tableSearch');
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            const filter = this.value.toLowerCase();
            const table = document.querySelector('table tbody');
            const rows = table.querySelectorAll('tr');
            
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(filter) ? '' : 'none';
            });
        });
    }

    // Toggle password visibility
    document.querySelectorAll('.toggle-password').forEach(toggle => {
        toggle.addEventListener('click', function() {
            const input = document.querySelector(this.getAttribute('data-target'));
            const icon = this.querySelector('i');
            
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                input.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });

    // Statistics counter animation
    animateCounters();
});

// Animate number counters
function animateCounters() {
    const counters = document.querySelectorAll('.stat-number');
    counters.forEach(counter => {
        const target = parseInt(counter.textContent);
        let current = 0;
        const increment = target / 50;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                counter.textContent = target;
                clearInterval(timer);
            } else {
                counter.textContent = Math.floor(current);
            }
        }, 20);
    });
}

// Print results function
function printResults() {
    window.print();
}

// Export results as CSV
function exportToCSV() {
    const table = document.querySelector('table');
    let csv = [];
    const rows = table.querySelectorAll('tr');
    
    rows.forEach(row => {
        const cols = row.querySelectorAll('td, th');
        const rowData = Array.from(cols).map(col => col.textContent);
        csv.push(rowData.join(','));
    });
    
    const csvFile = new Blob([csv.join('\n')], { type: 'text/csv' });
    const downloadLink = document.createElement('a');
    downloadLink.download = 'election_results.csv';
    downloadLink.href = window.URL.createObjectURL(csvFile);
    downloadLink.style.display = 'none';
    document.body.appendChild(downloadLink);
    downloadLink.click();
    document.body.removeChild(downloadLink);
}
```

### Step 8: Create static/css/style.css (Optional Enhancement)

```css
/* Additional Custom Styles */
:root {
    --primary: #4361ee;
    --secondary: #3f37c9;
    --success: #06d6a0;
    --danger: #ef476f;
    --warning: #ffd60a;
    --info: #4cc9f0;
    --dark: #1d3557;
    --light: #f1faee;
}

/* Smooth scrolling */
html {
    scroll-behavior: smooth;
}

/* Custom card styles */
.card {
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.card:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 35px rgba(0, 0, 0, 0.2);
}

/* Candidate card selection */
.candidate-card {
    transition: all 0.3s ease;
    cursor: pointer;
    border: 2px solid #dee2e6;
}

.candidate-card:hover {
    border-color: var(--primary);
    box-shadow: 0 5px 15px rgba(67, 97, 238, 0.3);
}

.candidate-card.selected,
.candidate-card:has(input:checked) {
    border-color: var(--success) !important;
    background-color: rgba(6, 214, 160, 0.05) !important;
}

/* Button loading state */
.btn-loading {
    position: relative;
    pointer-events: none;
}

.btn-loading::after {
    content: "";
    position: absolute;
    width: 16px;
    height: 16px;
    top: 50%;
    left: 50%;
    margin-left: -8px;
    margin-top: -8px;
    border: 2px solid #fff;
    border-radius: 50%;
    border-top-color: transparent;
    animation: spinner 0.6s linear infinite;
}

@keyframes spinner {
    to { transform: rotate(360deg); }
}

/* Progress bar animation */
.progress-bar {
    animation: progressAnimation 1s ease-out;
}

@keyframes progressAnimation {
    from { width: 0; }
}

/* Table row hover effect */
.table-hover tbody tr {
    transition: all 0.2s ease;
}

.table-hover tbody tr:hover {
    background-color: rgba(67, 97, 238, 0.05);
    transform: scale(1.01);
}

/* Alert animations */
.alert {
    animation: slideInDown 0.3s ease-out;
}

@keyframes slideInDown {
    from {
        opacity: 0;
        transform: translateY(-20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

/* Badge pulse effect */
.badge-pulse {
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

/* Loading spinner */
.spinner-border-custom {
    width: 3rem;
    height: 3rem;
    border-width: 0.3em;
}

/* Print styles */
@media print {
    .navbar, .footer, .btn, .no-print {
        display: none !important;
    }
    
    .card {
        box-shadow: none;
        border: 1px solid #ddd;
    }
}

/* Responsive adjustments */
@media (max-width: 768px) {
    .card {
        margin-bottom: 1rem;
    }
    
    .table-responsive {
        font-size: 0.875rem;
    }
}
```

---

## 🗄️ Database Information

### Database Type: SQLite
- **File:** `voting_system.db` (auto-created)
- **Location:** Same directory as `app.py`
- **No separate installation required!**

### Database Tables:

1. **users** - Stores voter and admin accounts
2. **positions** - Election positions (CR, GR, etc.)
3. **candidates** - Candidate information and votes
4. **votes** - Individual vote records for audit
5. **election_settings** - System configuration

### Database Schema Visualization:

```
┌─────────────────┐
│     USERS       │
├─────────────────┤
│ id (PK)         │
│ username        │
│ password        │
│ full_name       │
│ email           │
│ roll_number     │
│ is_admin        │
│ has_voted       │
└─────────────────┘
        │
        │ (user_id)
        ▼
┌─────────────────┐       ┌──────────────────┐
│  CANDIDATES     │───────│   POSITIONS      │
├─────────────────┤       ├──────────────────┤
│ id (PK)         │       │ id (PK)          │
│ position_id (FK)│◄──────│ position_name    │
│ user_id (FK)    │       │ description      │
│ manifesto       │       │ is_active        │
│ is_approved     │       └──────────────────┘
│ vote_count      │
└─────────────────┘
        │
        │ (candidate_id)
        ▼
┌─────────────────┐
│     VOTES       │
├─────────────────┤
│ id (PK)         │
│ voter_id (FK)   │
│ candidate_id(FK)│
│ position_id(FK) │
│ voted_at        │
└─────────────────┘
```

---

## 🎯 Database Management

### Reset Database:
```bash
# Windows
del voting_system.db

# Linux/Mac
rm voting_system.db
```

Then restart the application:
```bash
python app.py
```

### View Database Content (Optional):
Install SQLite Browser:
```bash
pip install sqlite-web
```

Run:
```bash
sqlite_web voting_system.db
```

### Backup Database:
```bash
# Windows
copy voting_system.db voting_system_backup.db

# Linux/Mac
cp voting_system.db voting_system_backup.db
```

---

## 🚀 Running the Application

### First Time Setup:

1. **Navigate to project directory:**
```bash
cd voting_system
```

2. **Activate virtual environment:**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Run the application:**
```bash
python app.py
```

4. **Access the application:**
```
http://localhost:5000
or
http://127.0.0.1:5000
```

### Default Admin Login:
- **Username:** `admin`
- **Password:** `admin123`

---

## 🔧 Troubleshooting

### Problem: "Username, email, or roll number already exists"

**Solution 1: Reset Database**
```bash
# Stop the application (Ctrl+C)
# Delete database
del voting_system.db  # Windows
rm voting_system.db   # Linux/Mac

# Restart application
python app.py
```

**Solution 2: Use Different Credentials**
Try registering with:
- Different username
- Different email
- Different roll number

### Problem: "Template not found"

**Solution:** Ensure folder structure is correct:
```
voting_system/
├── app.py
└── templates/
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    ├── vote.html
    ├── results.html
    └── admin/
        ├── dashboard.html
        ├── candidates.html
        └── positions.html
```

### Problem: "Module not found"

**Solution:** Install dependencies:
```bash
pip install Flask Werkzeug
```

### Problem: Port already in use

**Solution:** Change port in `app.py`:
```python
# At the bottom of app.py
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5001)  # Changed from 5000 to 5001
```

---

## 📊 Testing Checklist

- [ ] Application starts without errors
- [ ] Home page loads at `http://localhost:5000`
- [ ] Can access registration page
- [ ] Can register new user successfully
- [ ] Can login with registered user
- [ ] Admin can login with default credentials
- [ ] Can view positions on home page
- [ ] Can cast vote (for regular users)
- [ ] Can view results page
- [ ] Admin can access dashboard
- [ ] Admin can approve candidates
- [ ] Admin can add new positions
- [ ] Admin can reset election

---

## 📝 Sample Test Data

### Test Voter 1:
- Full Name: John Doe
- Roll Number: CS-2023-001
- Email: john@student.com
- Username: john_doe
- Password: password123

### Test Voter 2:
- Full Name: Jane Smith
- Roll Number: CS-2023-002
- Email: jane@student.com
- Username: jane_smith
- Password: password123

---

## 🎓 Usage Guide

### For Students (Voters):

1. **Register:**
   - Go to Registration page
   - Fill in all details
   - Use unique username, email, and roll number
   - Click Register

2. **Login:**
   - Enter your username and password
   - Click Login

3. **Vote:**
   - Click "Vote Now" in navigation
   - Select one candidate per position
   - Click "Submit Vote"
   - Confirmation will be shown

4. **View Results:**
   - Click "Results" in navigation
   - View vote counts and percentages

### For Admin:

1. **Login:**
   - Username: `admin`
   - Password: `admin123`

2. **Manage Positions:**
   - Add new positions (CR, GR, Sports Rep, etc.)
   - View existing positions

3. **Approve Candidates:**
   - Review pending candidates
   - Approve or reject

4. **Monitor Election:**
   - View statistics
   - Check voter turnout
   - View results

5. **Reset Election:**
   - Use with caution
   - Clears all votes
   - Resets voter status

---

## 🔒 Security Features

✅ Password hashing (Werkzeug)
✅ Session management
✅ SQL injection prevention
✅ One vote per user enforcement
✅ Admin-only route protection
✅ Input validation
✅ XSS prevention

---

## 🆘 Support

If you encounter any issues:

1. Check the troubleshooting section above
2. Verify all files are in correct locations
3. Ensure database file permissions are correct
4. Check Python and Flask versions
5. Review error messages in terminal

---

**Your voting system is now fully configured and ready to use! 🎉**

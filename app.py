"""
Smart Voting System for Class Elections
Main Application File (app.py)
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
from functools import wraps
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)

# Database configuration
DATABASE = 'voting_system.db'

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with tables"""
    conn = get_db()
    cursor = conn.cursor()

    # Users table (voters and admin)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            roll_number TEXT UNIQUE,
            is_admin INTEGER DEFAULT 0,
            has_voted INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Positions table (CR, GR, etc.)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS positions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            position_name TEXT NOT NULL,
            description TEXT,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Candidates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            position_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            manifesto TEXT,
            image_url TEXT,
            is_approved INTEGER DEFAULT 1,
            vote_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (position_id) REFERENCES positions(id),
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(position_id, user_id)
        )
    ''')

    # Votes table (for transparency and audit)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id INTEGER NOT NULL,
            candidate_id INTEGER NOT NULL,
            position_id INTEGER NOT NULL,
            voted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (voter_id) REFERENCES users(id),
            FOREIGN KEY (candidate_id) REFERENCES candidates(id),
            FOREIGN KEY (position_id) REFERENCES positions(id),
            UNIQUE(voter_id, position_id)
        )
    ''')

    # Election settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS election_settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key TEXT UNIQUE NOT NULL,
            setting_value TEXT NOT NULL
        )
    ''')

    # Insert default admin
    try:
        cursor.execute('''
            INSERT INTO users (username, password, full_name, email, is_admin)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', generate_password_hash('admin123'), 'System Administrator',
              'admin@voting.com', 1))
    except sqlite3.IntegrityError:
        pass

    # Insert default positions
    positions = [
        ('Class Representative (CR)', 'Lead and represent the entire class'),
        ('Group Representative (GR)', 'Represent specific student groups'),
        ('Sports Representative', 'Coordinate sports activities and events'),
        ('Cultural Representative', 'Manage cultural programs and festivals')
    ]

    for pos in positions:
        try:
            cursor.execute('INSERT INTO positions (position_name, description) VALUES (?, ?)', pos)
        except sqlite3.IntegrityError:
            pass

    # Insert default settings
    try:
        cursor.execute('''
            INSERT INTO election_settings (setting_key, setting_value)
            VALUES ('voting_enabled', 'true')
        ''')
    except sqlite3.IntegrityError:
        pass

    # Create sample candidates for testing (only if no candidates exist)
    cursor.execute('SELECT COUNT(*) FROM candidates')
    if cursor.fetchone()[0] == 0:
        # Create some test voters first
        test_users = [
            ('john_doe', 'John Doe', 'john@student.com', 'CS-001'),
            ('jane_smith', 'Jane Smith', 'jane@student.com', 'CS-002'),
            ('bob_wilson', 'Bob Wilson', 'bob@student.com', 'CS-003'),
            ('alice_brown', 'Alice Brown', 'alice@student.com', 'CS-004'),
            ('charlie_davis', 'Charlie Davis', 'charlie@student.com', 'CS-005'),
            ('emma_johnson', 'Emma Johnson', 'emma@student.com', 'CS-006')
        ]

        for username, full_name, email, roll in test_users:
            try:
                cursor.execute('''
                    INSERT INTO users (username, password, full_name, email, roll_number)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, generate_password_hash('password123'), full_name, email, roll))
            except sqlite3.IntegrityError:
                pass

        # Create candidates for each position
        cursor.execute('SELECT id FROM positions')
        positions = cursor.fetchall()

        candidate_data = [
            (1, 2, 'I will work to improve communication between students and faculty.'),
            (1, 3, 'Strong leadership and dedication to student welfare.'),
            (2, 4, 'I will ensure every group voice is heard and represented.'),
            (2, 5, 'Experience in group coordination and conflict resolution.'),
            (3, 6, 'Passionate about sports and organizing exciting tournaments.'),
            (3, 7, 'Former team captain with excellent organizational skills.'),
            (4, 4, 'Creative ideas for cultural events and celebrations.'),
            (4, 5, 'Experience in organizing successful cultural programs.')
        ]

        for pos_id, user_id, manifesto in candidate_data:
            try:
                cursor.execute('''
                    INSERT INTO candidates (position_id, user_id, manifesto, is_approved)
                    VALUES (?, ?, ?, 1)
                ''', (pos_id, user_id, manifesto))
            except sqlite3.IntegrityError:
                pass

    conn.commit()
    conn.close()

# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash('Admin access required', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# Routes
@app.route('/')
def index():
    """Home page"""
    conn = get_db()
    positions = conn.execute('SELECT * FROM positions WHERE is_active = 1').fetchall()

    stats = {
        'total_voters': conn.execute('SELECT COUNT(*) FROM users WHERE is_admin = 0').fetchone()[0],
        'total_votes': conn.execute('SELECT COUNT(*) FROM votes').fetchone()[0],
        'total_candidates': conn.execute('SELECT COUNT(*) FROM candidates WHERE is_approved = 1').fetchone()[0]
    }

    conn.close()
    return render_template('index.html', positions=positions, stats=stats)

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Voter registration"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        full_name = request.form['full_name']
        email = request.form['email']
        roll_number = request.form['roll_number']

        conn = get_db()
        try:
            conn.execute('''
                INSERT INTO users (username, password, full_name, email, roll_number)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, generate_password_hash(password), full_name, email, roll_number))
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username, email, or roll number already exists', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = bool(user['is_admin'])
            session['full_name'] = user['full_name']
            flash(f'Welcome, {user["full_name"]}!', 'success')

            if session['is_admin']:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('voting_page'))
        else:
            flash('Invalid credentials', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('Logged out successfully', 'info')
    return redirect(url_for('index'))

@app.route('/vote')
@login_required
def voting_page():
    """Main voting page"""
    conn = get_db()

    # Check if user has voted
    user = conn.execute('SELECT has_voted FROM users WHERE id = ?',
                       (session['user_id'],)).fetchone()

    if user['has_voted']:
        flash('You have already voted!', 'warning')
        return redirect(url_for('results'))

    # Get all active positions with candidates
    positions = conn.execute('SELECT * FROM positions WHERE is_active = 1').fetchall()

    voting_data = []
    for position in positions:
        candidates = conn.execute('''
            SELECT c.*, u.full_name, u.roll_number
            FROM candidates c
            JOIN users u ON c.user_id = u.id
            WHERE c.position_id = ? AND c.is_approved = 1
        ''', (position['id'],)).fetchall()

        if len(candidates) > 0:  # Only include positions that have candidates
            voting_data.append({
                'position': position,
                'candidates': candidates
            })

    conn.close()

    if len(voting_data) == 0:
        flash('No candidates available for voting at the moment.', 'info')
        return redirect(url_for('index'))

    return render_template('vote.html', voting_data=voting_data)

@app.route('/submit_vote', methods=['POST'])
@login_required
def submit_vote():
    """Submit votes"""
    conn = get_db()

    # Check if already voted
    user = conn.execute('SELECT has_voted FROM users WHERE id = ?',
                       (session['user_id'],)).fetchone()

    if user['has_voted']:
        flash('You have already voted!', 'danger')
        return redirect(url_for('results'))

    try:
        vote_count = 0
        # Get all position votes
        for key, value in request.form.items():
            if key.startswith('position_'):
                position_id = int(key.split('_')[1])
                candidate_id = int(value)

                # Record vote
                conn.execute('''
                    INSERT INTO votes (voter_id, candidate_id, position_id)
                    VALUES (?, ?, ?)
                ''', (session['user_id'], candidate_id, position_id))

                # Update candidate vote count
                conn.execute('''
                    UPDATE candidates SET vote_count = vote_count + 1
                    WHERE id = ?
                ''', (candidate_id,))

                vote_count += 1

        if vote_count == 0:
            flash('Please select at least one candidate!', 'warning')
            return redirect(url_for('voting_page'))

        # Mark user as voted
        conn.execute('UPDATE users SET has_voted = 1 WHERE id = ?',
                    (session['user_id'],))

        conn.commit()
        flash(f'Your vote has been recorded successfully! You voted for {vote_count} position(s).', 'success')
        return redirect(url_for('results'))

    except Exception as e:
        conn.rollback()
        flash(f'Error submitting vote: {str(e)}', 'danger')
        return redirect(url_for('voting_page'))
    finally:
        conn.close()

@app.route('/results')
def results():
    """View election results"""
    conn = get_db()

    positions = conn.execute('SELECT * FROM positions WHERE is_active = 1').fetchall()

    results_data = []
    for position in positions:
        candidates = conn.execute('''
            SELECT c.*, u.full_name, u.roll_number
            FROM candidates c
            JOIN users u ON c.user_id = u.id
            WHERE c.position_id = ? AND c.is_approved = 1
            ORDER BY c.vote_count DESC
        ''', (position['id'],)).fetchall()

        if len(candidates) > 0:  # Only show positions with candidates
            total_votes = sum(c['vote_count'] for c in candidates)

            results_data.append({
                'position': position,
                'candidates': candidates,
                'total_votes': total_votes
            })

    conn.close()
    return render_template('results.html', results_data=results_data)

@app.route('/apply_candidate', methods=['GET', 'POST'])
@login_required
def apply_candidate():
    """Apply as a candidate"""
    if session.get('is_admin'):
        flash('Admins cannot apply as candidates', 'warning')
        return redirect(url_for('admin_dashboard'))

    conn = get_db()

    if request.method == 'POST':
        position_id = request.form['position_id']
        manifesto = request.form['manifesto']

        try:
            # Check if already applied for this position
            existing = conn.execute('''
                SELECT * FROM candidates WHERE user_id = ? AND position_id = ?
            ''', (session['user_id'], position_id)).fetchone()

            if existing:
                flash('You have already applied for this position!', 'warning')
            else:
                conn.execute('''
                    INSERT INTO candidates (position_id, user_id, manifesto, is_approved)
                    VALUES (?, ?, ?, 1)
                ''', (position_id, session['user_id'], manifesto))
                conn.commit()
                flash('Your candidacy application has been submitted!', 'success')
                return redirect(url_for('index'))
        except Exception as e:
            flash(f'Error applying as candidate: {str(e)}', 'danger')
        finally:
            conn.close()

    conn = get_db()
    positions = conn.execute('SELECT * FROM positions WHERE is_active = 1').fetchall()
    conn.close()

    return render_template('apply_candidate.html', positions=positions)

@app.route('/admin')
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    conn = get_db()

    stats = {
        'total_voters': conn.execute('SELECT COUNT(*) FROM users WHERE is_admin = 0').fetchone()[0],
        'total_votes': conn.execute('SELECT COUNT(*) FROM votes').fetchone()[0],
        'total_candidates': conn.execute('SELECT COUNT(*) FROM candidates').fetchone()[0],
        'voted_count': conn.execute('SELECT COUNT(*) FROM users WHERE has_voted = 1').fetchone()[0]
    }

    pending_candidates = conn.execute('''
        SELECT c.*, u.full_name, p.position_name
        FROM candidates c
        JOIN users u ON c.user_id = u.id
        JOIN positions p ON c.position_id = p.id
        WHERE c.is_approved = 0
    ''').fetchall()

    conn.close()
    return render_template('admin/dashboard.html', stats=stats,
                         pending_candidates=pending_candidates)

@app.route('/admin/candidates')
@admin_required
def manage_candidates():
    """Manage candidates"""
    conn = get_db()

    candidates = conn.execute('''
        SELECT c.*, u.full_name, u.roll_number, p.position_name
        FROM candidates c
        JOIN users u ON c.user_id = u.id
        JOIN positions p ON c.position_id = p.id
        ORDER BY c.created_at DESC
    ''').fetchall()

    conn.close()
    return render_template('admin/candidates.html', candidates=candidates)

@app.route('/admin/approve_candidate/<int:candidate_id>')
@admin_required
def approve_candidate(candidate_id):
    """Approve candidate"""
    conn = get_db()
    conn.execute('UPDATE candidates SET is_approved = 1 WHERE id = ?', (candidate_id,))
    conn.commit()
    conn.close()
    flash('Candidate approved successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/add_candidate', methods=['POST'])
@admin_required
def add_candidate():
    """Add new candidate (admin)"""
    conn = get_db()

    user_id = request.form['user_id']
    position_id = request.form['position_id']
    manifesto = request.form['manifesto']

    try:
        # Check if user is already a candidate for this position
        existing = conn.execute('''
            SELECT * FROM candidates WHERE user_id = ? AND position_id = ?
        ''', (user_id, position_id)).fetchone()

        if existing:
            flash('This user is already a candidate for this position!', 'warning')
        else:
            conn.execute('''
                INSERT INTO candidates (position_id, user_id, manifesto, is_approved)
                VALUES (?, ?, ?, 1)
            ''', (position_id, user_id, manifesto))
            conn.commit()
            flash('Candidate added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding candidate: {str(e)}', 'danger')
    finally:
        conn.close()

    return redirect(url_for('manage_candidates'))

@app.route('/admin/edit_candidate/<int:candidate_id>', methods=['POST'])
@admin_required
def edit_candidate(candidate_id):
    """Edit candidate information"""
    conn = get_db()

    manifesto = request.form['manifesto']

    try:
        conn.execute('''
            UPDATE candidates SET manifesto = ? WHERE id = ?
        ''', (manifesto, candidate_id))
        conn.commit()
        flash('Candidate updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating candidate: {str(e)}', 'danger')
    finally:
        conn.close()

    return redirect(url_for('manage_candidates'))

@app.route('/admin/delete_candidate/<int:candidate_id>')
@admin_required
def delete_candidate(candidate_id):
    """Delete candidate"""
    conn = get_db()

    # First delete associated votes
    conn.execute('DELETE FROM votes WHERE candidate_id = ?', (candidate_id,))
    # Then delete candidate
    conn.execute('DELETE FROM candidates WHERE id = ?', (candidate_id,))
    conn.commit()
    conn.close()
    flash('Candidate deleted successfully', 'success')
    return redirect(url_for('manage_candidates'))

@app.route('/admin/positions', methods=['GET', 'POST'])
@admin_required
def manage_positions():
    """Manage positions"""
    conn = get_db()

    if request.method == 'POST':
        position_name = request.form['position_name']
        description = request.form['description']

        conn.execute('''
            INSERT INTO positions (position_name, description)
            VALUES (?, ?)
        ''', (position_name, description))
        conn.commit()
        flash('Position added successfully', 'success')
        return redirect(url_for('manage_positions'))

    positions = conn.execute('SELECT * FROM positions').fetchall()
    conn.close()
    return render_template('admin/positions.html', positions=positions)

@app.route('/admin/delete_position/<int:position_id>')
@admin_required
def delete_position(position_id):
    """Delete position"""
    conn = get_db()
    # Check if position has candidates
    candidates = conn.execute('SELECT COUNT(*) FROM candidates WHERE position_id = ?',
                             (position_id,)).fetchone()[0]
    if candidates > 0:
        flash('Cannot delete position with existing candidates!', 'danger')
    else:
        conn.execute('DELETE FROM positions WHERE id = ?', (position_id,))
        conn.commit()
        flash('Position deleted successfully', 'success')
    conn.close()
    return redirect(url_for('manage_positions'))

@app.route('/admin/reset_election')
@admin_required
def reset_election():
    """Reset all votes"""
    conn = get_db()
    conn.execute('DELETE FROM votes')
    conn.execute('UPDATE candidates SET vote_count = 0')
    conn.execute('UPDATE users SET has_voted = 0 WHERE is_admin = 0')
    conn.commit()
    conn.close()
    flash('Election reset successfully', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    init_db()
    print("\n" + "="*50)
    print("🗳️  SMART VOTING SYSTEM STARTED")
    print("="*50)
    print("\n📍 Access the application at: http://localhost:5000")
    print("\n👤 Default Admin Login:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n👥 Test Voter Login (pre-created):")
    print("   Username: john_doe")
    print("   Password: password123")
    print("\n" + "="*50 + "\n")
    app.run(debug=True, port=5000)
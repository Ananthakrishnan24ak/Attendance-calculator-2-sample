from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from models import db, User, College, Semester, Timetable, Calendar
from config import config
import csv
from datetime import datetime, timedelta
import os
import pdfplumber
from PIL import Image
import pytesseract

def create_app(config_name='development'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:12345@localhost:5432/attendance_tracker'
    
    # Initialize extensions
    db.init_app(app)
    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Create upload folder
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # ===================== auth routes =====================
    
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            college_name = request.form.get('college_name')
            
            if not email or not password or not college_name:
                return jsonify({'error': 'All fields are required'}), 400
            
            if User.query.filter_by(email=email).first():
                return jsonify({'error': 'Email already registered'}), 400
            
            # Get or create college
            college = College.query.filter_by(name=college_name).first()
            if not college:
                college = College(name=college_name)
                db.session.add(college)
                db.session.commit()
            
            # Create user
            user = User(email=email, college_id=college.id)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            login_user(user)
            return jsonify({'success': True, 'redirect': url_for('index')})
        
        return render_template('register.html')
    
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            
            user = User.query.filter_by(email=email).first()
            if user and user.check_password(password):
                login_user(user)
                return jsonify({'success': True, 'redirect': url_for('index')})
            else:
                return jsonify({'error': 'Invalid email or password'}), 401
        
        return render_template('login.html')
    
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        return redirect(url_for('login'))
    
    # ===================== main routes =====================
    
    @app.route('/')
    @login_required
    def index():
        semesters = Semester.query.filter_by(college_id=current_user.college_id).all()
        return render_template('index.html', semesters=semesters, user=current_user)
    
    @app.route('/api/get-college-semesters')
    @login_required
    def get_college_semesters():
        """Get all semesters for user's college"""
        semesters = Semester.query.filter_by(college_id=current_user.college_id).all()
        return jsonify({
            'success': True,
            'semesters': [
                {'id': s.id, 'name': s.name, 'start_date': s.start_date.isoformat(), 
                 'end_date': s.end_date.isoformat()}
                for s in semesters
            ]
        })
    
    @app.route('/api/create-semester', methods=['POST'])
    @login_required
    def create_semester():
        """Create a new semester"""
        data = request.json
        
        semester = Semester.query.filter_by(
            college_id=current_user.college_id,
            name=data['name']
        ).first()
        
        if semester:
            return jsonify({'error': 'Semester already exists'}), 400
        
        new_semester = Semester(
            college_id=current_user.college_id,
            name=data['name'],
            start_date=datetime.strptime(data['start_date'], '%Y-%m-%d').date(),
            end_date=datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        )
        db.session.add(new_semester)
        db.session.commit()
        
        return jsonify({'success': True, 'semester_id': new_semester.id})
    
    @app.route('/api/get-semester-timetable/<int:semester_id>')
    @login_required
    def get_semester_timetable(semester_id):
        """Get timetable for a semester"""
        timetables = Timetable.query.filter_by(
            college_id=current_user.college_id,
            semester_id=semester_id
        ).all()
        
        return jsonify({
            'success': True,
            'count': len(timetables),
            'timetable': [
                {'id': t.id, 'name': t.course_name, 'days': t.days, 'time': t.time}
                for t in timetables
            ]
        })
    
    @app.route('/api/get-semester-holidays/<int:semester_id>')
    @login_required
    def get_semester_holidays(semester_id):
        """Get holidays for a semester"""
        holidays = Calendar.query.filter_by(
            college_id=current_user.college_id,
            semester_id=semester_id
        ).all()
        
        return jsonify({
            'success': True,
            'holidays': [str(h.holiday_date) for h in holidays]
        })
    
    @app.route('/api/upload-timetable', methods=['POST'])
    @login_required
    def upload_timetable():
        """Upload timetable from CSV file"""
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        semester_id = request.form.get('semester_id')
        if not semester_id:
            return jsonify({'error': 'Semester ID required'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if file_ext not in {'csv', 'txt'}:
            return jsonify({'error': 'Invalid file type. Use CSV or TXT'}), 400
        
        try:
            stream = file.stream.read().decode('utf-8', errors='ignore').splitlines()
            timetable = []
            csv_reader = csv.DictReader(stream)
            
            for row in csv_reader:
                if row.get('Course Name') and row.get('Days'):
                    existing = Timetable.query.filter_by(
                        college_id=current_user.college_id,
                        semester_id=int(semester_id),
                        course_name=row['Course Name'].strip()
                    ).first()
                    
                    if not existing:
                        timetable_entry = Timetable(
                            college_id=current_user.college_id,
                            semester_id=int(semester_id),
                            course_name=row['Course Name'].strip(),
                            days=row['Days'].strip(),
                            time=row.get('Time', 'N/A').strip()
                        )
                        db.session.add(timetable_entry)
                        timetable.append({
                            'name': timetable_entry.course_name,
                            'days': timetable_entry.days,
                            'time': timetable_entry.time
                        })
            
            db.session.commit()
            return jsonify({'success': True, 'timetable': timetable, 'count': len(timetable)})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': f'Error processing file: {str(e)}'}), 400
    
    @app.route('/api/upload-calendar', methods=['POST'])
    @login_required
    def upload_calendar():
        """Upload semester calendar from CSV, PDF, or Image file"""
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        semester_id = request.form.get('semester_id')
        if not semester_id:
            return jsonify({'error': 'Semester ID required'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        file_ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
        if file_ext not in {'csv', 'txt', 'pdf', 'jpg', 'jpeg', 'png'}:
            return jsonify({'error': 'Invalid file type. Use CSV, PDF, JPG, or PNG'}), 400
        
        try:
            if file_ext == 'pdf':
                text = extract_text_from_pdf(file)
            elif file_ext in ['jpg', 'jpeg', 'png']:
                text = extract_text_from_image(file)
            else:
                text = file.stream.read().decode('utf-8', errors='ignore')
            
            holidays = parse_dates_from_text(text)
            
            # Store in database
            for holiday_date_str in holidays:
                holiday_date = datetime.strptime(holiday_date_str, '%Y-%m-%d').date()
                
                existing = Calendar.query.filter_by(
                    college_id=current_user.college_id,
                    semester_id=int(semester_id),
                    holiday_date=holiday_date
                ).first()
                
                if not existing:
                    calendar_entry = Calendar(
                        college_id=current_user.college_id,
                        semester_id=int(semester_id),
                        holiday_date=holiday_date
                    )
                    db.session.add(calendar_entry)
            
            db.session.commit()
            return jsonify({'success': True, 'holidays': holidays})
        except Exception as e:
            db.session.rollback()
            return jsonify({'error': f'Error processing file: {str(e)}'}), 400
    
    @app.route('/api/calculate', methods=['POST'])
    @login_required
    def calculate():
        """Calculate attendance data"""
        data = request.json
        semester_id = data.get('semester_id')
        
        if not semester_id:
            return jsonify({'error': 'Semester ID required'}), 400
        
        try:
            semester = Semester.query.get(int(semester_id))
            if not semester or semester.college_id != current_user.college_id:
                return jsonify({'error': 'Semester not found'}), 404
            
            start_date = semester.start_date
            end_date = semester.end_date
            target_percentage = float(data['target_percentage'])
            
            # Get holidays from database
            holidays = Calendar.query.filter_by(
                college_id=current_user.college_id,
                semester_id=int(semester_id)
            ).all()
            holiday_dates = [h.holiday_date for h in holidays]
            
            # Get timetable from database
            timetables = Timetable.query.filter_by(
                college_id=current_user.college_id,
                semester_id=int(semester_id)
            ).all()
            
            if not timetables:
                return jsonify({'error': 'No timetable found for this semester'}), 400
            
            timetable = [
                {'name': t.course_name, 'days': t.days, 'time': t.time}
                for t in timetables
            ]
            
            # Calculate
            total_semester_days = calculate_total_days(start_date, end_date, holiday_dates)
            day_count = count_classes_per_day(timetable)
            
            total_classes = 0
            for day_name in day_count:
                day_index = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].index(day_name)
                current = start_date
                day_occurrences = 0
                while current <= end_date:
                    if current.weekday() == day_index and current not in holiday_dates:
                        day_occurrences += 1
                    current += timedelta(days=1)
                total_classes += day_occurrences * day_count[day_name]
            
            min_classes_to_attend = (target_percentage * total_classes) / 100
            classes_can_skip = total_classes - min_classes_to_attend
            avg_classes_per_day = total_classes / (total_semester_days) if total_semester_days > 0 else 1
            leave_days = int(classes_can_skip / max(avg_classes_per_day, 1))
            
            result = {
                'success': True,
                'total_semester_days': total_semester_days,
                'total_classes': int(total_classes),
                'min_classes_to_attend': int(min_classes_to_attend),
                'classes_can_skip': int(classes_can_skip),
                'leave_days': leave_days,
                'courses': len(timetable),
                'target_percentage': target_percentage,
                'day_distribution': day_count
            }
            
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 400
    
    # ===================== helper functions =====================
    
    def extract_text_from_pdf(file):
        """Extract text from PDF file"""
        try:
            file.seek(0)
            text = ""
            with pdfplumber.open(file) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"PDF extraction failed: {str(e)}")
    
    def extract_text_from_image(file):
        """Extract text from image using OCR"""
        try:
            file.seek(0)
            image = Image.open(file)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            raise Exception(f"Image OCR failed: {str(e)}")
    
    def parse_dates_from_text(text):
        """Parse dates from extracted text"""
        holidays = []
        date_formats = [
            '%Y-%m-%d', '%d-%m-%Y', '%m-%d-%Y',
            '%Y/%m/%d', '%d/%m/%Y', '%m/%d/%Y',
            '%d-%b-%Y', '%d-%B-%Y', '%b-%d-%Y', '%B-%d-%Y'
        ]
        
        for line in text.split('\n'):
            for word in line.split():
                word_clean = word.strip('.,;:')
                for date_format in date_formats:
                    try:
                        date = datetime.strptime(word_clean, date_format).date()
                        date_str = str(date)
                        if date_str not in holidays:
                            holidays.append(date_str)
                        break
                    except ValueError:
                        continue
        
        return holidays
    
    def calculate_total_days(start_date, end_date, holidays):
        """Calculate total working days excluding holidays"""
        current = start_date
        total_days = 0
        while current <= end_date:
            if current not in holidays:
                total_days += 1
            current += timedelta(days=1)
        return total_days
    
    def count_classes_per_day(timetable):
        """Count classes for each day of week"""
        day_count = {
            'Monday': 0, 'Tuesday': 0, 'Wednesday': 0,
            'Thursday': 0, 'Friday': 0, 'Saturday': 0, 'Sunday': 0
        }
        for course in timetable:
            days = course['days'].split(',')
            for day in days:
                day = day.strip()
                if day in day_count:
                    day_count[day] += 1
        return day_count
    
    @app.before_request
    def create_tables():
        db.create_all()
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)

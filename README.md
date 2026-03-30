# Attendance Tracking System with DBMS

A comprehensive web-based attendance tracking system with **PostgreSQL database integration**, **user authentication**, and **college-based data sharing**. 

## Key Features

✨ **Enhanced DBMS Features:**
- 🔐 **User Authentication** - Email/password login and registration
- 🏫 **College-Based System** - All users from the same college automatically share timetables and calendars
- 💾 **Database Integration** - PostgreSQL stores all user data, semesters, timetables, and holidays
- 📚 **Multi-Semester Support** - Track attendance for multiple semesters
- 🔄 **Shared College Resources** - Once a timetable/calendar is uploaded, other students from the same college can use it

**Core Functionality:**
- 📅 Semester calendar management with holiday support
- 📚 Timetable management (upload or manual entry)
- 📊 Calculates total classes and attendance metrics
- 🚫 **Shows how many classes you can skip** while maintaining target attendance %
- 📈 Estimated leave days based on your timetable
- 📋 Day-wise class distribution chart

## System Architecture

### Database Schema
```
Users → Colleges ← Timetables
           ↓ 
        Semesters → Calendars
```

- **Users**: Store user credentials and college affiliation
- **Colleges**: College names (shared across all users from same college)
- **Semesters**: Per-college semesters with date ranges
- **Timetables**: Per-semester course schedules (shared within college)
- **Calendars**: Per-semester holidays (shared within college)

## Installation

### Requirements
- Python 3.7+
- PostgreSQL 10+
- Tesseract OCR (for PDF/image support)

### Step 1: PostgreSQL Setup

**Windows:**
1. Download from https://www.postgresql.org/download/windows/
2. Install and remember your password
3. Create a new database:
   ```sql
   CREATE DATABASE attendance_tracker;
   ```

**macOS:**
```bash
brew install postgresql@14
brew services start postgresql@14
createdb attendance_tracker
```

**Linux (Ubuntu):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo -u postgres createdb attendance_tracker
```

### Step 2: Install Python Dependencies

```bash
cd attendance_tracker
pip install -r requirements.txt
```

### Step 3: Configure Environment

Edit `.env` file with your PostgreSQL credentials:
```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-change-in-production

# PostgreSQL Connection
DATABASE_URL=postgresql://username:password@localhost:5432/attendance_tracker
```

Example for Windows with default postgres user:
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/attendance_tracker
```

### Step 4: Tesseract Installation (Optional, for PDF/Image support)

**Windows:**
1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run installer (standard installation to `C:\Program Files\Tesseract-OCR`)

**macOS:**
```bash
brew install tesseract
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

### Step 5: Run the Application

```bash
python app.py
```

Open your browser: http://localhost:5000

## Usage

### Registration & Login

1. **Register Account**
   - Enter your college name
   - Create email and password
   - All users from the same college will share resources

2. **Login**
   - Use your email and password
   - Access your college's shared timetables and calendars

### Creating a Semester

1. Click **"+ New Semester"** button
2. Enter semester name (e.g., "Spring 2024")
3. Select start and end dates
4. Click **Create Semester**

### Uploading Timetable

**CSV Format:**
```
Course Name,Days,Time
Mathematics,Monday Wednesday Friday,09:00-10:00
Physics,Tuesday Thursday,10:00-11:30
Chemistry,Monday Wednesday,14:00-15:30
```

**Upload Steps:**
1. Select semester from dropdown
2. Go to **Upload Files** tab
3. Upload timetable CSV
4. Data automatically shared with other college students

### Uploading Calendar

Supports: **CSV**, **PDF**, **JPG/PNG images**

**CSV Format:**
```
Date,Type
2024-12-25,Holiday
2024-12-26,Holiday
2025-01-26,Holiday
```

**Features:**
- Automatic date extraction from PDF/images
- Dates shared with all college students for that semester
- Prevents duplicate entries

### Calculating Attendance

1. Select target attendance % (default 75%)
2. Ensure timetable and holidays are uploaded
3. Click **Calculate Attendance**
4. View results:
   - Total classes in semester
   - Minimum classes to attend
   - **Classes you can skip**
   - Estimated leave days

## Example Workflow

**Day 1: Student from MIT registers**
- Registers with college name "MIT"
- Creates "Spring 2024" semester (Feb 1 - May 31)
- Uploads timetable with 6 courses
- Uploads college calendar with 5 holidays

**Day 2: Another MIT student joins**
- Registers, selects MIT as college
- Logs in and chooses "Spring 2024"
- **Timetable and holidays automatically loaded!**
- No need to upload again
- Can immediately calculate attendance

## Management

### Viewing Semester Data
- Select semester from dropdown
- Go to **View Data** tab
- See all uploaded timetables and holidays for that semester

### Updating Data
- To add more courses: Upload timetable again
- To add more holidays: Upload calendar again
- System automatically prevents duplicates

## Database Operations

### Connecting to Database (Advanced)

```bash
# Connect to PostgreSQL
psql attendance_tracker

# View tables
\dt

# Query users
SELECT email, college_id FROM users;

# Query semesters
SELECT * FROM semesters;
```

## Tips for Administrators

1. **Database Backup:**
   ```bash
   pg_dump attendance_tracker > backup.sql
   ```

2. **Database Restore:**
   ```bash
   psql attendance_tracker < backup.sql
   ```

3. **Reset Database:**
   ```bash
   dropdb attendance_tracker
   createdb attendance_tracker
   python app.py  # This creates tables automatically
   ```

## Security Notes

- ⚠️ Change `SECRET_KEY` in `.env` for production
- ⚠️ Never commit `.env` file to version control
- ⚠️ Use strong PostgreSQL passwords in production
- ⚠️ Set `FLASK_DEBUG=False` in production

## File Structure

```
attendance_tracker/
├── app.py                 # Main Flask application (database routes)
├── models.py              # Database models (SQLAlchemy ORM)
├── config.py              # Configuration settings
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this!)
├── README.md              # This file
├── templates/
│   ├── index.html         # Main application page
│   ├── login.html         # Login page
│   └── register.html      # Registration page
├── static/
│   ├── style.css          # Styling
│   └── script.js          # Client-side logic
├── uploads/               # Temporary file uploads
└── sample_*.csv           # Sample files for testing
```

## Troubleshooting

### "No module named 'psycopg2'"
```bash
pip install psycopg2-binary
```

### "Database connection refused"
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Test connection: `psql attendance_tracker`

### "Tesseract not found"
- Reinstall Tesseract OCR
- Add to Python path if needed

### "Port 5000 already in use"
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID [PID] /F

# Linux/Mac
lsof -i :5000
kill -9 [PID]
```

## Support & Contributing

For issues or suggestions, please check:
1. PostgreSQL is running and accessible
2. `.env` file is configured correctly
3. All dependencies are installed

## License

Open source - Feel free to modify and use!

---

**Made with ❤️ for Better Attendance Management with Database Integration**

## Usage

### Methods to Add Timetable

#### Method 1: Upload CSV File
1. Go to the **Upload Files** tab
2. Upload your timetablemultiple ways:

1. **Via CSV Upload**
   ```
   Date,Type
   2024-12-25,Holiday
   2024-12-26,Holiday
   ```

2. **Via PDF Upload**
   Upload a PDF calendar/document containing dates in any format (YYYY-MM-DD, DD/MM/YYYY, etc.)

3. **Via Image Upload (JPG/PNG)**
   Upload a screenshot or image of a calendar - the system will extract dates using OCR

4. Enter courses in the format:
   ```
   Course Name | Days | Time
   Mathematics | Monday, Wednesday, Friday | 09:00-10:00
   Physics | Tuesday, Thursday | 10:00-11:30
   ```

### Adding Holiday Dates

You can add holidays in two ways:

1. **Via Calendar Upload (CSV)**
   ```
   Date,Type
   2024-12-25,Holiday
   2024-12-26,Holiday
   ```

2. **Manual Entry**
   Enter dates in YYYY-MM-DD format:
   ```
   2024-12-25
   2024-12-26
   ```

### Calculating Attendance

1. Set your **Semester Start Date** and **End Date**
2. Enter your **Target Attendance %** (e.g., 75%, 80%)
3. Add your **timetable** (upload or manual)
4. Add **holidays** (if any)
5. Click **Calculate Attendance**

## Understanding Results

### Example Scenario
- **Total Semester Days**: 120 days
- **Total Classes**: 360 classes
- **Target Attendance**: 75%
- **Min Classes to Attend**: 270 classes
- **Classes You Can Skip**: 90 classes  ← Can miss this many classes
- **Estimated Leave Days**: 15 days (approx)

### What Does "Classes You Can Skip" Mean?
If you attend the minimum required classes to maintain 75% attendance, you can skip/miss up to this many classes. If you skip more than this number, your attendance will fall below 75%.

### How Are Leave Days Calculated?
Leave days are estimated based on the average number of classes per day. If you have multiple classes per day, taking 1 leave day means missing multiple classes.

## Sample Files

The project includes sample files to test:
- `sample_timetable.csv` - Sample course timetable
- `sample_calendar.csv` - Sample calendar with holidays

## File Structure

```
attendance_tracker/
├── app.py                 # Flask application (backend logic)
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── style.css         # Styling
│   └── script.js         # Client-side logic
├── uploads/              # Folder for uploaded files
├── sample_timetable.csv  # Sample timetable
└── sample_calendar.csv   # Sample calendar
```

## Tips for Accurate Results

1. **Accurate Timetable**: Include all courses and correct days/times
2. **Day Format**: Use proper day names (Monday, Tuesday, etc.)
3. **Holiday Dates**: Include all college holidays and breaks
4. **Realistic Target**: Set a realistic attendance percentage
5. **Regular Check**: Update as semester progresses to track actual attendance

## Frequently Asked Questions

**Q: How is the number of classes calculated?**
A: The system counts how many times each day occurs in the semester and multiplies by the number of classes on that day.

**Q: Can I modify my data after calculation?**
A: Yes! Click "Reset" to clear all data and start fresh, or modify fields and recalculate.

**Q: What if I have different class durations?**
A: The system counts each course as one class regardless of duration. If you have double periods, list them separately.

**Q: Can this predict my actual attendance?**
A: This only shows what's possible mathematically. Your actual attendance results depend on your actual class attendance.

## License

Open source - Feel free to modify and use!

## Support

For issues or suggestions, please create an issue or contact the developer.

---

Made with ❤️ for Better Academic Planning

# Faculty Management System (Flask + SQLite)

## Run
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py

Open http://127.0.0.1:5000 and click "Seed Sample Data".

## Features
- Entities: Department, Faculty, Course, Subject, Classroom, CourseRoom, Student, StudentEnrollment, Teaches, LeaveRequest, Attendance
- Create + list for all key tables
- Reports: teaching load, attendance percent, students per course, faculty leave history
- Schema mirrors the BCNF/DDL from the case-study


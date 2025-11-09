\
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, text
import os, datetime

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///fms.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

class Department(db.Model):
    DepartmentID = db.Column(db.Integer, primary_key=True)
    DeptName = db.Column(db.String(200), nullable=False)
    Location = db.Column(db.String(200))
    Budget = db.Column(db.Numeric(12,2))
    HOD_FacultyID = db.Column(db.Integer)
    EstablishedYear = db.Column(db.Integer)

class Faculty(db.Model):
    FacultyID = db.Column(db.Integer, primary_key=True)
    FirstName = db.Column(db.String(100), nullable=False)
    LastName = db.Column(db.String(100))
    Email = db.Column(db.String(200), unique=True)
    Phone = db.Column(db.String(20))
    DepartmentID = db.Column(db.Integer, db.ForeignKey("department.DepartmentID"))
    Designation = db.Column(db.String(100))
    JoinDate = db.Column(db.Date)
    Salary = db.Column(db.Numeric(10,2))
    IsActive = db.Column(db.Boolean, default=True)

class Course(db.Model):
    CourseID = db.Column(db.Integer, primary_key=True)
    CourseName = db.Column(db.String(200), nullable=False)
    Credits = db.Column(db.Integer)
    Duration = db.Column(db.Integer)
    CourseType = db.Column(db.String(100))
    DepartmentID = db.Column(db.Integer, db.ForeignKey("department.DepartmentID"))

class Subject(db.Model):
    SubjectID = db.Column(db.Integer, primary_key=True)
    SubjectName = db.Column(db.String(200), nullable=False)
    SubjectCode = db.Column(db.String(50))
    CourseID = db.Column(db.Integer, db.ForeignKey("course.CourseID"))
    Credits = db.Column(db.Integer)
    Semester = db.Column(db.Integer)
    SubjectType = db.Column(db.String(50))

class Classroom(db.Model):
    RoomID = db.Column(db.Integer, primary_key=True)
    RoomNumber = db.Column(db.String(50), nullable=False)
    Capacity = db.Column(db.Integer)
    Building = db.Column(db.String(100))
    RoomType = db.Column(db.String(50))
    HasProjector = db.Column(db.Boolean)

class CourseRoom(db.Model):
    CourseID = db.Column(db.Integer, db.ForeignKey("course.CourseID"), primary_key=True)
    RoomID = db.Column(db.Integer, db.ForeignKey("classroom.RoomID"), primary_key=True)

class Student(db.Model):
    StudentID = db.Column(db.Integer, primary_key=True)
    FirstName = db.Column(db.String(100))
    LastName = db.Column(db.String(100))
    Email = db.Column(db.String(200), unique=True)
    Phone = db.Column(db.String(20))
    DateOfBirth = db.Column(db.Date)
    EnrollmentYear = db.Column(db.Integer)
    CurrentSemester = db.Column(db.Integer)
    CGPA = db.Column(db.Numeric(4,2))
    AdmissionDate = db.Column(db.Date)
    IsActive = db.Column(db.Boolean, default=True)

class StudentEnrollment(db.Model):
    StudentID = db.Column(db.Integer, db.ForeignKey("student.StudentID"), primary_key=True)
    CourseID = db.Column(db.Integer, db.ForeignKey("course.CourseID"), primary_key=True)
    ClassroomID = db.Column(db.Integer, db.ForeignKey("classroom.RoomID"))
    EnrollmentYear = db.Column(db.Integer)

class Teaches(db.Model):
    FacultyID = db.Column(db.Integer, db.ForeignKey("faculty.FacultyID"), primary_key=True)
    SubjectID = db.Column(db.Integer, db.ForeignKey("subject.SubjectID"), primary_key=True)
    Semester = db.Column(db.Integer, primary_key=True)
    AcademicYear = db.Column(db.Integer)
    StartDate = db.Column(db.Date)
    EndDate = db.Column(db.Date)

class LeaveRequest(db.Model):
    LeaveID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    FacultyID = db.Column(db.Integer, db.ForeignKey("faculty.FacultyID"), nullable=False)
    LeaveType = db.Column(db.String(50))
    FromDate = db.Column(db.Date)
    ToDate = db.Column(db.Date)
    Reason = db.Column(db.Text)
    Status = db.Column(db.String(50))
    AppliedOn = db.Column(db.DateTime)
    ApprovedBy = db.Column(db.String(200))
    ApprovalDate = db.Column(db.Date)

class Attendance(db.Model):
    StudentID = db.Column(db.Integer, db.ForeignKey("student.StudentID"), primary_key=True)
    SubjectID = db.Column(db.Integer, db.ForeignKey("subject.SubjectID"), primary_key=True)
    AttendanceDate = db.Column(db.Date, primary_key=True)
    Status = db.Column(db.String(20))
    MarkedBy = db.Column(db.String(200))
    Remarks = db.Column(db.Text)

@app.template_filter("fullname")
def fullname(obj):
    return f"{obj.FirstName} {obj.LastName}".strip()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/seed")
def seed():
    db.create_all()
    if Department.query.count()==0:
        d = Department(DeptName="Computer Science", Location="Main Block", Budget=500000, EstablishedYear=2005)
        db.session.add(d)
        db.session.flush()
        f = Faculty(FirstName="Ravi", LastName="Kumar", Email="ravi.kumar@example.edu", Phone="9876543210",
                    DepartmentID=d.DepartmentID, Designation="Professor", JoinDate=datetime.date(2018,7,1),
                    Salary=90000.00, IsActive=True)
        db.session.add(f)
        db.session.flush()
        d.HOD_FacultyID = f.FacultyID
        c = Course(CourseName="BSc CS", Credits=120, Duration=36, CourseType="Undergraduate", DepartmentID=d.DepartmentID)
        db.session.add(c)
        db.session.flush()
        s = Subject(SubjectName="Data Structures", SubjectCode="CS201", CourseID=c.CourseID, Credits=4, Semester=2, SubjectType="Core")
        db.session.add(s)
        room = Classroom(RoomNumber="A101", Capacity=60, Building="Main", RoomType="Lecture", HasProjector=True)
        db.session.add(room)
        db.session.flush()
        cr = CourseRoom(CourseID=c.CourseID, RoomID=room.RoomID)
        db.session.add(cr)
        st = Student(FirstName="Anita", LastName="Singh", Email="anita@example.com", Phone="9123456789",
                     DateOfBirth=datetime.date(2005,4,15), EnrollmentYear=2024, CurrentSemester=1, CGPA=0.00,
                     AdmissionDate=datetime.date(2024,7,1), IsActive=True)
        db.session.add(st)
        db.session.flush()
        se = StudentEnrollment(StudentID=st.StudentID, CourseID=c.CourseID, ClassroomID=room.RoomID, EnrollmentYear=2024)
        db.session.add(se)
        t = Teaches(FacultyID=f.FacultyID, SubjectID=s.SubjectID, Semester=2, AcademicYear=2024,
                    StartDate=datetime.date(2024,7,15), EndDate=datetime.date(2024,12,15))
        db.session.add(t)
        a = Attendance(StudentID=st.StudentID, SubjectID=s.SubjectID, AttendanceDate=datetime.date(2025,9,29),
                       Status="Present", MarkedBy="Ravi Kumar", Remarks="Good participation")
        db.session.add(a)
        l = LeaveRequest(FacultyID=f.FacultyID, LeaveType="Medical", FromDate=datetime.date(2025,10,1),
                         ToDate=datetime.date(2025,10,5), Reason="Health issues", Status="Approved",
                         AppliedOn=datetime.datetime(2025,9,30,12,0,0), ApprovedBy="Dean", ApprovalDate=datetime.date(2025,9,30))
        db.session.add(l)
        db.session.commit()
    return redirect(url_for("index"))

def list_rows(query, extra_cols=None):
    rows = []
    for r in query:
        d = r.__dict__.copy()
        d.pop("_sa_instance_state", None)
        if "FirstName" in d and "LastName" in d:
            d["FullName"] = f"{d.get('FirstName','')} {d.get('LastName','')}".strip()
        rows.append(type("Row", (), d))
    return rows

@app.route("/departments")
def departments():
    rows = list_rows(Department.query.order_by(Department.DepartmentID).all())
    return render_template("Department_list.html", rows=rows)

@app.route("/departments/add", methods=["GET","POST"])
def add_department():
    if request.method=="POST":
        dep = Department(DeptName=request.form["DeptName"], Location=request.form.get("Location") or None,
                         Budget=request.form.get("Budget") or None, EstablishedYear=request.form.get("EstablishedYear") or None)
        db.session.add(dep); db.session.commit()
        return redirect(url_for("departments"))
    return render_template("Department_form.html", options={})

@app.route("/faculty")
def faculty():
    rows = list_rows(Faculty.query.order_by(Faculty.FacultyID).all())
    return render_template("Faculty_list.html", rows=rows)

@app.route("/faculty/add", methods=["GET","POST"])
def add_faculty():
    if request.method=="POST":
        join_date = datetime.date.fromisoformat(request.form["JoinDate"]) if request.form.get("JoinDate") else None
        fac = Faculty(FirstName=request.form["FirstName"], LastName=request.form.get("LastName"),
                      Email=request.form.get("Email"), Phone=request.form.get("Phone"),
                      DepartmentID=int(request.form["DepartmentID"]), Designation=request.form.get("Designation"),
                      JoinDate=join_date, Salary=request.form.get("Salary") or None, IsActive=True)
        db.session.add(fac); db.session.commit()
        return redirect(url_for("faculty"))
    deps = [(d.DepartmentID, d.DeptName) for d in Department.query.all()]
    return render_template("Faculty_form.html", options={"DepartmentID": deps})

@app.route("/courses")
def courses():
    rows = list_rows(Course.query.order_by(Course.CourseID).all())
    return render_template("Course_list.html", rows=rows)

@app.route("/courses/add", methods=["GET","POST"])
def add_course():
    if request.method=="POST":
        c = Course(CourseName=request.form["CourseName"], Credits=request.form.get("Credits") or None,
                   Duration=request.form.get("Duration") or None, CourseType=request.form.get("CourseType"),
                   DepartmentID=int(request.form["DepartmentID"]))
        db.session.add(c); db.session.commit()
        return redirect(url_for("courses"))
    deps = [(d.DepartmentID, d.DeptName) for d in Department.query.all()]
    return render_template("Course_form.html", options={"DepartmentID": deps})

@app.route("/subjects")
def subjects():
    rows = list_rows(Subject.query.order_by(Subject.SubjectID).all())
    return render_template("Subject_list.html", rows=rows)

@app.route("/subjects/add", methods=["GET","POST"])
def add_subject():
    if request.method=="POST":
        s = Subject(SubjectName=request.form["SubjectName"], SubjectCode=request.form.get("SubjectCode"),
                    CourseID=int(request.form["CourseID"]), Credits=request.form.get("Credits") or None,
                    Semester=request.form.get("Semester") or None, SubjectType=request.form.get("SubjectType"))
        db.session.add(s); db.session.commit()
        return redirect(url_for("subjects"))
    courses = [(c.CourseID, c.CourseName) for c in Course.query.all()]
    return render_template("Subject_form.html", options={"CourseID": courses})

@app.route("/classrooms")
def classrooms():
    rows = list_rows(Classroom.query.order_by(Classroom.RoomID).all())
    return render_template("Classroom_list.html", rows=rows)

@app.route("/classrooms/add", methods=["GET","POST"])
def add_classroom():
    if request.method=="POST":
        cl = Classroom(RoomNumber=request.form["RoomNumber"], Capacity=request.form.get("Capacity") or None,
                       Building=request.form.get("Building"), RoomType=request.form.get("RoomType"),
                       HasProjector=bool(int(request.form.get("HasProjector") or "0")))
        db.session.add(cl); db.session.commit()
        return redirect(url_for("classrooms"))
    return render_template("Classroom_form.html", options={})

@app.route("/enrollments")
def enrollments():
    rows = list_rows(StudentEnrollment.query.order_by(StudentEnrollment.StudentID).all())
    return render_template("Enrollment_list.html", rows=rows)

@app.route("/enrollments/add", methods=["GET","POST"])
def add_enrollment():
    if request.method=="POST":
        se = StudentEnrollment(StudentID=int(request.form["StudentID"]), CourseID=int(request.form["CourseID"]),
                               ClassroomID=int(request.form["ClassroomID"]), EnrollmentYear=int(request.form["EnrollmentYear"]))
        db.session.add(se); db.session.commit()
        return redirect(url_for("enrollments"))
    students = [(s.StudentID, f"{s.FirstName} {s.LastName}") for s in Student.query.all()]
    courses = [(c.CourseID, c.CourseName) for c in Course.query.all()]
    rooms = [(r.RoomID, r.RoomNumber) for r in Classroom.query.all()]
    return render_template("Enrollment_form.html", options={"StudentID":students, "CourseID":courses, "ClassroomID":rooms})

@app.route("/courserooms")
def courserooms():
    rows = list_rows(CourseRoom.query.order_by(CourseRoom.CourseID).all())
    return render_template("CourseRoom_list.html", rows=rows)

@app.route("/courserooms/add", methods=["GET","POST"])
def add_course_room():
    if request.method=="POST":
        cr = CourseRoom(CourseID=int(request.form["CourseID"]), RoomID=int(request.form["RoomID"]))
        db.session.add(cr); db.session.commit()
        return redirect(url_for("courserooms"))
    courses = [(c.CourseID, c.CourseName) for c in Course.query.all()]
    rooms = [(r.RoomID, r.RoomNumber) for r in Classroom.query.all()]
    return render_template("CourseRoom_form.html", options={"CourseID":courses, "RoomID":rooms})

@app.route("/students")
def students():
    rows = list_rows(Student.query.order_by(Student.StudentID).all())
    return render_template("Student_list.html", rows=rows)

@app.route("/students/add", methods=["GET","POST"])
def add_student():
    if request.method=="POST":
        dob = datetime.date.fromisoformat(request.form["DateOfBirth"]) if request.form.get("DateOfBirth") else None
        adm = datetime.date.fromisoformat(request.form["AdmissionDate"]) if request.form.get("AdmissionDate") else None
        st = Student(FirstName=request.form["FirstName"], LastName=request.form.get("LastName"),
                     Email=request.form.get("Email"), Phone=request.form.get("Phone"),
                     DateOfBirth=dob, EnrollmentYear=int(request.form.get("EnrollmentYear") or 0),
                     CurrentSemester=int(request.form.get("CurrentSemester") or 0),
                     CGPA=float(request.form.get("CGPA") or 0), AdmissionDate=adm,
                     IsActive=bool(int(request.form.get("IsActive") or "1")))
        db.session.add(st); db.session.commit()
        return redirect(url_for("students"))
    return render_template("Student_form.html", options={})

@app.route("/teaches")
def teaches():
    rows = list_rows(Teaches.query.order_by(Teaches.FacultyID, Teaches.SubjectID).all())
    return render_template("Teaches_list.html", rows=rows)

@app.route("/teaches/add", methods=["GET","POST"])
def add_teaches():
    if request.method=="POST":
        sd = datetime.date.fromisoformat(request.form["StartDate"]) if request.form.get("StartDate") else None
        ed = datetime.date.fromisoformat(request.form["EndDate"]) if request.form.get("EndDate") else None
        t = Teaches(FacultyID=int(request.form["FacultyID"]), SubjectID=int(request.form["SubjectID"]),
                    Semester=int(request.form["Semester"]), AcademicYear=int(request.form.get("AcademicYear") or 0),
                    StartDate=sd, EndDate=ed)
        db.session.add(t); db.session.commit()
        return redirect(url_for("teaches"))
    facs = [(f.FacultyID, f"{f.FirstName} {f.LastName}") for f in Faculty.query.all()]
    subs = [(s.SubjectID, s.SubjectName) for s in Subject.query.all()]
    return render_template("Teaches_form.html", options={"FacultyID":facs, "SubjectID":subs})

@app.route("/leaves")
def leaves():
    rows = list_rows(LeaveRequest.query.order_by(LeaveRequest.LeaveID).all())
    return render_template("Leave_list.html", rows=rows)

@app.route("/leaves/add", methods=["GET","POST"])
def add_leave():
    if request.method=="POST":
        applied = None
        if request.form.get("AppliedOn"):
            applied = datetime.datetime.fromisoformat(request.form["AppliedOn"])
        lr = LeaveRequest(FacultyID=int(request.form["FacultyID"]), LeaveType=request.form.get("LeaveType"),
                          FromDate=datetime.date.fromisoformat(request.form["FromDate"]) if request.form.get("FromDate") else None,
                          ToDate=datetime.date.fromisoformat(request.form["ToDate"]) if request.form.get("ToDate") else None,
                          Reason=request.form.get("Reason"), Status=request.form.get("Status"),
                          AppliedOn=applied, ApprovedBy=request.form.get("ApprovedBy"),
                          ApprovalDate=datetime.date.fromisoformat(request.form["ApprovalDate"]) if request.form.get("ApprovalDate") else None)
        db.session.add(lr); db.session.commit()
        return redirect(url_for("leaves"))
    facs = [(f.FacultyID, f"{f.FirstName} {f.LastName}") for f in Faculty.query.all()]
    return render_template("Leave_form.html", options={"FacultyID":facs})

@app.route("/attendance")
def attendance():
    rows = list_rows(Attendance.query.order_by(Attendance.AttendanceDate.desc()).all())
    return render_template("Attendance_list.html", rows=rows)

@app.route("/attendance/add", methods=["GET","POST"])
def add_attendance():
    if request.method=="POST":
        a = Attendance(StudentID=int(request.form["StudentID"]), SubjectID=int(request.form["SubjectID"]),
                       AttendanceDate=datetime.date.fromisoformat(request.form["AttendanceDate"]),
                       Status=request.form.get("Status"), MarkedBy=request.form.get("MarkedBy"),
                       Remarks=request.form.get("Remarks"))
        db.session.add(a); db.session.commit()
        return redirect(url_for("attendance"))
    students = [(s.StudentID, f"{s.FirstName} {s.LastName}") for s in Student.query.all()]
    subs = [(s.SubjectID, s.SubjectName) for s in Subject.query.all()]
    return render_template("Attendance_form.html", options={"StudentID":students, "SubjectID":subs})

@app.route("/reports")
def reports():
    return render_template("Reports.html")

@app.route("/reports/teaching-load")
def report_teaching_load():
    q = db.session.execute(text("""
        SELECT f.FacultyID,
               (f.FirstName || ' ' || COALESCE(f.LastName,'')) AS FacultyName,
               t.Semester,
               COUNT(*) AS SubjectsCount
        FROM Teaches t
        JOIN Faculty f ON t.FacultyID = f.FacultyID
        GROUP BY f.FacultyID, FacultyName, t.Semester
        ORDER BY f.FacultyID, t.Semester
    """))
    rows = [dict(r._mapping) for r in q]
    return {"rows": rows}

@app.route("/reports/attendance-percent")
def report_attendance_percent():
    student_id = request.args.get("student_id", type=int)
    subject_id = request.args.get("subject_id", type=int)
    if not student_id or not subject_id:
        return {"error":"student_id and subject_id required"}, 400
    q = db.session.execute(text("""
        SELECT s.StudentID,
               (s.FirstName || ' ' || COALESCE(s.LastName,'')) AS StudentName,
               sub.SubjectName,
               ROUND(SUM(CASE WHEN a.Status='Present' THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) AS AttendancePercent
        FROM Attendance a
        JOIN Student s ON a.StudentID = s.StudentID
        JOIN Subject sub ON a.SubjectID = sub.SubjectID
        WHERE s.StudentID = :sid AND sub.SubjectID = :subid
    """), {"sid": student_id, "subid": subject_id})
    rows = [dict(r._mapping) for r in q]
    return {"rows": rows}

@app.route("/reports/students-per-course")
def report_students_per_course():
    q = db.session.execute(text("""
        SELECT c.CourseName, COUNT(se.StudentID) AS TotalStudents
        FROM StudentEnrollment se
        JOIN Course c ON se.CourseID = c.CourseID
        GROUP BY c.CourseName
    """))
    rows = [dict(r._mapping) for r in q]
    return {"rows": rows}

@app.route("/reports/faculty-leave-history")
def report_faculty_leave_history():
    fid = request.args.get("faculty_id", type=int)
    if not fid:
        return {"error":"faculty_id required"}, 400
    q = db.session.execute(text("""
        SELECT f.FirstName, f.LastName, l.LeaveType, l.FromDate, l.ToDate, l.Status
        FROM LeaveRequest l
        JOIN Faculty f ON l.FacultyID = f.FacultyID
        WHERE f.FacultyID = :fid
        ORDER BY l.FromDate DESC
    """), {"fid": fid})
    rows = [dict(r._mapping) for r in q]
    return {"rows": rows}

def options_for_form():
    return {}

@app.route("/set-hod/<int:dept_id>/<int:faculty_id>")
def set_hod(dept_id, faculty_id):
    d = Department.query.get_or_404(dept_id)
    d.HOD_FacultyID = faculty_id
    db.session.commit()
    return redirect(url_for("departments"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(host="0.0.0.0", port=5000, debug=True)

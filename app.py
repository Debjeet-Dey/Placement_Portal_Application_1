from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, User, Company, Student, PlacementDrive, Application

app=Flask(__name__)
app.secret_key='24f2008604_debjeet_dey_placement_portal_app'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placementDatabase.db'

db.init_app(app)

@app.route('/')
def home():
    return render_template('landing_page.html')

@app.route('/login', methods=['POST','GET'])
def login():
    if request.method=='POST':
        email_ent=request.form.get('email')
        password_ent=request.form.get('password')

        user=User.query.filter_by(email=email_ent).first()
        if not user:
            flash("User dosen't exists! Please Register first","danger")
            return redirect(url_for('home'))
        if user.password!=password_ent:
            flash("Wrong credentials! Retry","danger")
            return render_template("/auth/login.html")
        
        session['user_id'] = user.id


        if user.is_admin==True:
            session['role'] = 'admin'
            flash("Admin Login Successful! ","success")
            return redirect(url_for('admin_dashboard'))
        
        if user.blacklist==True:
            session.clear()
            flash("Blacklisted by admin, Contact Admin","danger")
            return render_template("/auth/login.html")
        
        company=Company.query.filter_by(user_id=user.id).first()
        if user.is_company==True and company.approval=='accepted':
            session['role'] = 'company'
            flash("Company Login Successful! ","success")
            return redirect(url_for('company_dashboard'))
        
        if user.is_company==True and company.approval=='pending':
            session.clear()
            flash("Not yet approved by Admin ","info")
            return render_template("/auth/login.html")
        
        if user.is_company==True and company.approval=='rejected':
            session.clear()
            flash("Rejected by Admin","danger")
            return render_template("/auth/login.html")
        
        session['role'] = 'student'
        flash("Student Login Successful! ","success")
        return redirect(url_for('student_dashboard'))

    return render_template("/auth/login.html")

@app.route('/register/student', methods=['POST','GET'])
def student_register():
    if request.method=='POST':
        name_ent=request.form.get('name')
        email_ent=request.form.get('email')
        password_ent=request.form.get('password')
        cgpa_ent=float(request.form.get('cgpa'))
        dept_ent=request.form.get('dept')
        skills_ent=request.form.get('skills')
        resume_ent=request.form.get('resume')

        check=User.query.filter_by(email=email_ent).first()
        if check:
            flash("User already exists", "danger")
            return render_template("/auth/student_register.html")
        newUser=User(name=name_ent,
                     email=email_ent,
                     password=password_ent)
        db.session.add(newUser)
        db.session.commit()
        addedUser=User.query.filter_by(email=email_ent).first()
        newStudent=Student(
            user_id=addedUser.id,
            name=name_ent,
            cgpa=cgpa_ent,
            dept=dept_ent,
            skills=skills_ent,
            resume=resume_ent
        )
        db.session.add(newStudent)
        db.session.commit()
        flash("Registered Successfully","success")
        return redirect(url_for('login'))
    return render_template("/auth/student_register.html")

@app.route('/register/company', methods=['POST','GET'])
def company_register():
    if request.method=='POST':
        comp_name_ent=request.form.get('company_name')
        email_ent=request.form.get('email')
        hr_cont_ent=request.form.get('hr_contact')
        industry_ent=request.form.get('industry')
        website_ent=request.form.get('website')
        password_ent=request.form.get('password')
        
        check=User.query.filter_by(email=email_ent).first()
        if check:
            flash("Company already exists", "danger")
            return render_template("/auth/company_register.html")
        
        newUser=User(name=comp_name_ent,
                     email=email_ent,
                     password=password_ent,
                     is_company=True)
        db.session.add(newUser)
        db.session.commit()
        addedUser=User.query.filter_by(email=email_ent).first()
        
        newComp=Company(
            user_id=addedUser.id,
            name=comp_name_ent,
            hr_contact=hr_cont_ent,
            industry=industry_ent,
            website=website_ent
        )
        db.session.add(newComp)
        db.session.commit()
        flash("Company accounts require admin approval before login","info")
        return redirect(url_for('login'))
    return render_template("/auth/company_register.html")






@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
    
    cur_time = datetime.utcnow().date()
    
    drives = PlacementDrive.query.all()

    changed = False
    for drive in drives:
        if drive.deadline < cur_time:
            drive.status = 'closed'
            changed = True
    if changed==True:
        db.session.commit()

    total_students=Student.query.count()
    total_comps=Company.query.filter_by(approval='accepted').count()
    total_drives=PlacementDrive.query.count()
    total_appli=Application.query.count()

    pend_comp=Company.query.filter_by(approval='pending').all()
    pend_drives = db.session.query(PlacementDrive, Company).join(Company).filter(PlacementDrive.status == 'pending').all()

    return render_template("/admin/admin_dash.html",
                            pend_comp=pend_comp,
                            pend_drives=pend_drives,
                            total_students=total_students,
                            total_comps=total_comps,
                            total_drives=total_drives,
                            total_appli=total_appli)

@app.route('/admin/company/accept/<int:comp_id>', methods=['POST'])
def accept_company(comp_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    comp=Company.query.filter_by(id=comp_id).first()
    comp.approval='accepted'
    db.session.commit()
    return redirect(url_for('admin_dashboard'))
@app.route('/admin/company/reject/<int:comp_id>', methods=['POST'])
def reject_company(comp_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    comp=Company.query.filter_by(id=comp_id).first()
    comp.approval='rejected'
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/drive/accept/<int:drive_id>', methods=['POST'])
def accept_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    drive=PlacementDrive.query.filter_by(id=drive_id).first()
    drive.status='approved'
    db.session.commit()

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/drive/reject/<int:drive_id>', methods=['POST'])
def reject_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    drive=PlacementDrive.query.filter_by(id=drive_id).first()
    drive.status='rejected'
    db.session.commit()

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/drive/close/<int:drive_id>', methods=['POST'])
def admin_close_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    drive=PlacementDrive.query.filter_by(id=drive_id).first()
    drive.status='closed'
    db.session.commit()

    return redirect(url_for('manage_drives'))


@app.route('/admin/manage/companies', methods=['POST','GET'])
def manage_companies():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))

    search_ent = request.args.get('search')

    if search_ent:
        companies = db.session.query(Company, User).join(User).filter(
            (Company.name.ilike(f"%{search_ent}%")) | 
            (Company.industry.ilike(f"%{search_ent}%"))
        ).all()
    else:
        companies = db.session.query(Company,User).join(User).all()

    return render_template("/admin/manage_companies.html", companies=companies, search_query=search_ent)

@app.route('/admin/blacklist_company/<int:comp_id>', methods=['POST'])
def blacklist_company(comp_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
    
    comp=Company.query.get(comp_id)
    user=User.query.get(comp.user_id)
    user.blacklist=True
    db.session.commit()
    flash("Company is Blacklisted","warning")    

    return redirect(url_for('manage_companies'))

@app.route('/admin/unblacklist_company/<int:comp_id>', methods=['POST'])
def unblacklist_company(comp_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
    
    comp=Company.query.get(comp_id)
    user=User.query.get(comp.user_id)
    user.blacklist=False
    db.session.commit()
    flash("Company is removed from Blacklist","warning")   

    return redirect(url_for('manage_companies'))


@app.route('/admin/company/edit/<int:comp_id>', methods=['GET', 'POST'])
def admin_edit_company(comp_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
        
    comp = Company.query.get(comp_id)
    user = User.query.get(comp.user_id)
    
    if request.method == 'POST':
        comp_name_ent = request.form.get('company_name')
        email_ent = request.form.get('email')
        hr_cont_ent = request.form.get('hr_contact')
        industry_ent = request.form.get('industry')
        website_ent = request.form.get('website')
        

        comp.name = comp_name_ent
        user.name = comp_name_ent
        user.email = email_ent
        comp.hr_contact = hr_cont_ent
        comp.industry = industry_ent
        comp.website = website_ent
        
        db.session.commit()
        flash(f"Company's profile updated successfully!", "success")
        return redirect(url_for('manage_companies'))
        
    return render_template("/admin/admin_edit_company.html", comp=comp, user=user)



@app.route('/admin/manage/students', methods=['POST','GET'])
def manage_students():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))

    search_ent = request.args.get('search')

    if search_ent:
        students = db.session.query(Student, User).join(User).filter(
            (Student.name.ilike(f"%{search_ent}%")) | 
            (Student.id.ilike(f"%{search_ent}%")) | 
            (User.email.ilike(f"%{search_ent}%"))
        ).all()
    else:
        students = db.session.query(Student,User).join(User).all()

    return render_template("/admin/manage_students.html", students=students, search_query=search_ent)


@app.route('/admin/student/edit/<int:stud_id>', methods=['GET', 'POST'])
def admin_edit_student(stud_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
        
    stud = Student.query.get(stud_id)
    user = User.query.filter_by(id=stud.user_id).first()
    
    if request.method == 'POST':
        name_ent = request.form.get('name')
        email_ent = request.form.get('email')
        cgpa_ent = float(request.form.get('cgpa'))
        dept_ent = request.form.get('dept')
        skills_ent = request.form.get('skills')
        resume_ent = request.form.get('resume')
        
        stud.name = name_ent
        user.name = name_ent
        user.email = email_ent
        stud.cgpa = cgpa_ent
        stud.dept = dept_ent
        stud.skills = skills_ent
        stud.resume = resume_ent
        
        db.session.commit()
        flash(f"Student's profile updated succesfully!", "success")
        return redirect(url_for('manage_students'))
        
    return render_template("/admin/admin_edit_student.html", stud=stud, user=user)


@app.route('/admin/blacklist_student/<int:stud_id>', methods=['POST'])
def blacklist_student(stud_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
    
    comp=Student.query.get(stud_id)
    user=User.query.get(comp.user_id)
    user.blacklist=True
    db.session.commit()
    flash("Student is Blacklisted","warning")    

    return redirect(url_for('manage_students'))

@app.route('/admin/unblacklist_student/<int:stud_id>', methods=['POST'])
def unblacklist_student(stud_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
    
    comp=Student.query.get(stud_id)
    user=User.query.get(comp.user_id)
    user.blacklist=False
    db.session.commit()
    flash("Student is removed from Blacklist","warning")   

    return redirect(url_for('manage_students'))



@app.route('/admin/manage/drives', methods=['POST','GET'])
def manage_drives():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))

    drives=db.session.query(PlacementDrive,Company).join(Company).all()
    search_ent = request.args.get('search')

    if search_ent:
        drives = db.session.query(PlacementDrive,Company).join(Company).filter(
            (Company.name.ilike(f"%{search_ent}%")) | 
            (PlacementDrive.id.ilike(f"%{search_ent}%")) | 
            (PlacementDrive.job_title.ilike(f"%{search_ent}%"))
        ).all()
    else:
        drives=db.session.query(PlacementDrive,Company).join(Company).all()

    return render_template("/admin/manage_drives.html",drives=drives)


@app.route('/admin/drive/delete/<int:drive_id>', methods=['POST'])
def admin_delete_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Admin", "danger")
        return redirect(url_for('login'))
        
    drive = PlacementDrive.query.filter_by(id=drive_id).first()
    
    Application.query.filter_by(drive_id=drive.id).delete()
    db.session.delete(drive)
    db.session.commit()
    
    flash("Placement drive permanently deleted.", "danger")
    return redirect(url_for('manage_drives'))



@app.route('/admin/manage/applications/<int:drive_id>', methods=['POST','GET'])
def manage_applications(drive_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    drive=PlacementDrive.query.filter_by(id=drive_id).first()
    app_details=db.session.query(Application,Student,User).join(Student, Application.student_id== Student.id).join(User, Student.user_id==User.id).filter(Application.drive_id == drive_id).all()
    return render_template("/admin/manage_applications.html",app_details=app_details,drive=drive)


@app.route('/admin/manage/applications/update/<int:app_id>', methods=['POST'])
def admin_update_appli_status(app_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    
    
    update=request.form.get('new_status')

    appli=Application.query.filter_by(id=app_id).first()
    appli.status=update
    drive_id = appli.drive_id
    db.session.commit()
    return redirect(url_for('manage_applications',drive_id=drive_id))













@app.route('/company/dashboard')
def company_dashboard():
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    

    cur_time = datetime.utcnow().date()
    
    drives = PlacementDrive.query.all()

    changed = False
    for drive in drives:
        if drive.deadline < cur_time:
            drive.status = 'closed'
            changed = True
    if changed==True:
        db.session.commit()


    company = Company.query.filter_by(user_id=session['user_id']).first()
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    
    dri_with_counts = [] 
    for drive in drives:
        count = Application.query.filter_by(drive_id=drive.id).count()
        dri_with_counts.append((drive, count))

    active_drives = PlacementDrive.query.filter_by(company_id=company.id, status='approved').count()
    total_appli=0
    total_short_appli=0
    for drive in drives:
        total_appli=total_appli+Application.query.filter_by(drive_id=drive.id).count()
        total_short_appli=total_short_appli+Application.query.filter_by(drive_id=drive.id, status='shortlisted').count()
    return render_template("/company/company_dash.html",comp=company,
                           drives=drives,
                           drives_with_counts=dri_with_counts,
                           active_drives=active_drives,
                           total_appli=total_appli,
                           total_short_appli=total_short_appli)


@app.route('/company/create/drive',methods=['POST','GET'])
def create_drive():
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    
    if request.method=='POST':
        job_title_ent=request.form.get('job_title')
        job_desc_ent=request.form.get('job_desc')
        elig_ent=request.form.get('elig')
        skills_ent=request.form.get('skills')
        experience_ent=request.form.get('experience')
        salary_range_ent=request.form.get('salary_range')
        deadline_ent=request.form.get('deadline')
        deadline_obj = datetime.strptime(deadline_ent, '%Y-%m-%d').date()

        company = Company.query.filter_by(user_id=session['user_id']).first()

        new_drive = PlacementDrive(
            company_id=company.id,
            job_title=job_title_ent,
            job_desc=job_desc_ent,
            elig=elig_ent,
            skills=skills_ent,           
            experience=experience_ent,   
            salary_range=salary_range_ent,
            deadline=deadline_obj
        )
        db.session.add(new_drive)
        db.session.commit()

        flash("Placement Drive created successfully! Waiting for Admin approval.", "success")
        return redirect(url_for('company_dashboard'))
    
    return render_template("/company/create_drive.html")

@app.route('/company/manage/drives', methods=['GET'])
def company_manage_drives():
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    
    company = Company.query.filter_by(user_id=session['user_id']).first()
    
    drives = PlacementDrive.query.filter_by(company_id=company.id).all()
    
    return render_template("/company/comp_manage_drives.html", drives=drives)


@app.route('/company/manage/applications/<int:drive_id>', methods=['GET'])
def company_manage_applications(drive_id):
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    
    company = Company.query.filter_by(user_id=session['user_id']).first()
    drive = PlacementDrive.query.get(drive_id)
    
    if drive.company_id != company.id:
        flash("Unauthorized access! You do not own this drive.", "danger")
        return redirect(url_for('company_dashboard'))

    app_details = db.session.query(Application, Student, User).join(Student, Application.student_id == Student.id).join(User, Student.user_id == User.id).filter(Application.drive_id == drive_id).all()
        
    return render_template("/company/comp_manage_applications.html", app_details=app_details, drive=drive)


@app.route('/company/manage/applications/update/<int:app_id>', methods=['POST'])
def company_update_appli_status(app_id):
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session! Please log in as Company", "danger")
        return redirect(url_for('login'))
    
    company = Company.query.filter_by(user_id=session['user_id']).first()
    appli = Application.query.get(app_id)
    drive = PlacementDrive.query.get(appli.drive_id)

    if drive.company_id != company.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('company_dashboard'))
    
    update = request.form.get('new_status')
    appli.status = update
    db.session.commit()
    
    return redirect(url_for('company_manage_applications', drive_id=drive.id))


@app.route('/company/drive/edit/<int:drive_id>', methods=['GET', 'POST'])
def company_edit_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session!", "danger")
        return redirect(url_for('login'))

    company = Company.query.filter_by(user_id=session['user_id']).first()
    drive = PlacementDrive.query.get(drive_id)

    if not drive or drive.company_id != company.id:
        flash("Unauthorized access!", "danger")
        return redirect(url_for('company_manage_drives'))

    if request.method == 'POST':
        job_title_ent=request.form.get('job_title')
        job_desc_ent=request.form.get('job_desc')
        elig_ent=request.form.get('elig')
        skills_ent=request.form.get('skills')
        experience_ent=request.form.get('experience')
        salary_range_ent=request.form.get('salary_range')
        deadline_ent=request.form.get('deadline')
        deadline_obj = datetime.strptime(deadline_ent, '%Y-%m-%d').date()

        drive.job_title = job_title_ent
        drive.job_desc = job_desc_ent
        drive.elig = elig_ent
        drive.skills = skills_ent
        drive.experience = experience_ent
        drive.salary_range = salary_range_ent
        drive.deadline = deadline_obj

        db.session.commit()
        flash("Placement drive updated successfully!", "success")
        return redirect(url_for('company_manage_drives'))

    return render_template("/company/company_edit_drive.html", drive=drive)


@app.route('/company/drive/close/<int:drive_id>', methods=['POST'])
def company_close_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session!", "danger")
        return redirect(url_for('login'))

    company = Company.query.filter_by(user_id=session['user_id']).first()
    drive = PlacementDrive.query.get(drive_id)

    if not drive or drive.company_id != company.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('company_manage_drives'))

    drive.status = 'closed'
    db.session.commit()
    flash("Drive closed. Students can no longer apply.", "info")

    return redirect(url_for('company_manage_drives'))


@app.route('/company/drive/delete/<int:drive_id>', methods=['POST'])
def company_delete_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'company':
        flash("Invalid session!", "danger")
        return redirect(url_for('login'))

    company = Company.query.filter_by(user_id=session['user_id']).first()
    drive = PlacementDrive.query.get(drive_id)

    if not drive or drive.company_id != company.id:
        flash("Unauthorized action!", "danger")
        return redirect(url_for('company_manage_drives'))
    
    Application.query.filter_by(drive_id=drive.id).delete()
    db.session.delete(drive)
    db.session.commit()
    flash("Placement drive permanently removed.", "danger")

    return redirect(url_for('company_manage_drives'))








@app.route('/student/dashboard', methods=['GET'])
def student_dashboard():
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Invalid session! Please log in as Student", "danger")
        return redirect(url_for('login'))
    

    cur_time = datetime.utcnow().date()
    
    drives = PlacementDrive.query.all()

    changed = False
    for drive in drives:
        if drive.deadline < cur_time:
            drive.status = 'closed'
            changed = True
    if changed==True:
        db.session.commit()


    student = Student.query.filter_by(user_id=session['user_id']).first()
    applied_count=Application.query.filter_by(student_id=student.id).count()
    shortlisted_count = Application.query.filter(
                        Application.student_id == student.id, 
                        Application.status.in_(['shortlisted', 'selected'])
                        ).count()

    noti = Application.query.filter(Application.student_id == student.id, Application.status != 'applied').all()
    
    search_ent = request.args.get('search')
    
    if search_ent:
        available_drives = db.session.query(PlacementDrive, Company).join(Company, PlacementDrive.company_id == Company.id).filter(PlacementDrive.status == 'approved').filter(
                (PlacementDrive.job_title.ilike(f"%{search_ent}%")) |
                (PlacementDrive.skills.ilike(f"%{search_ent}%")) |
                (Company.name.ilike(f"%{search_ent}%"))
            ).all()
    else:
        available_drives = db.session.query(PlacementDrive, Company).join(Company, PlacementDrive.company_id == Company.id).filter(PlacementDrive.status == 'approved').all()
            
    my_apps = db.session.query(Application, PlacementDrive).join(PlacementDrive, Application.drive_id == PlacementDrive.id).filter(Application.student_id == student.id).all()

    return render_template("/student/student_dash.html",
                           student=student,
                           applied_count=applied_count,
                           shortlisted_count=shortlisted_count, 
                           available_drives=available_drives,
                           my_apps=my_apps,
                           noti=noti,
                           search_query=search_ent)


@app.route('/student/apply/<int:drive_id>', methods=['POST'])
def apply_drive(drive_id):
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Invalid session! Please log in as Student", "danger")
        return redirect(url_for('login'))

    student = Student.query.filter_by(user_id=session['user_id']).first()

    existing_app = Application.query.filter_by(student_id=student.id, drive_id=drive_id).first()
    if existing_app:
        flash("You have already applied for this placement drive!", "warning")
        return redirect(url_for('student_dashboard'))

    new_app = Application(
        student_id=student.id,
        drive_id=drive_id,
        resume=student.resume
   )
    db.session.add(new_app)
    db.session.commit()

    flash("Application submitted successfully!", "success")
    return redirect(url_for('student_dashboard'))


@app.route('/student/profile', methods=['GET', 'POST'])
def student_profile():
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Invalid session!", "danger")
        return redirect(url_for('login'))
    
    student = Student.query.filter_by(user_id=session['user_id']).first()
    user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        student.cgpa = float(request.form.get('cgpa'))
        student.skills = request.form.get('skills')
        student.resume = request.form.get('resume')
        db.session.commit()
        
        flash("Profile updated successfully!", "success")
        return redirect(url_for('student_profile'))
        
    return render_template("/student/student_profile.html", student=student, user=user)

@app.route('/student/history', methods=['GET'])
def application_history():
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Invalid session! Please log in as Student", "danger")
        return redirect(url_for('login'))
        
    student = Student.query.filter_by(user_id=session['user_id']).first()

    history = db.session.query(Application, PlacementDrive, Company).join(PlacementDrive, Application.drive_id == PlacementDrive.id).join(Company, PlacementDrive.company_id == Company.id).filter(Application.student_id == student.id).order_by(Application.date.desc()).all()

    return render_template("/student/application_history.html", history=history)



@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "success")
    return redirect(url_for('login'))
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(email="admin@gmail.com").first()
        
        if not admin:
            new_admin = User(
                name="Admin",
                email="admin@gmail.com",
                password="123", 
                is_admin=True
            )
            db.session.add(new_admin)
            db.session.commit()
            print("Admin user created successfully.")
        else:
            print("Admin already exists. Skipping.")
    app.run(debug=True)
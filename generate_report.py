# Needs: pip install python-docx
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

# FORMATTING CONSTANTS
FONT_NAME = "Calibri"
SIZE_MAIN_TITLE = 18
SIZE_CHAPTER = 16
SIZE_SECTION = 14
SIZE_SUBSECTION = 12
SIZE_NORMAL = 12
SIZE_TABLE = 11

def set_font(run, font_name=FONT_NAME, size_pt=SIZE_NORMAL, bold=False):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    r = run._element
    rFonts = r.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        r.append(rFonts)
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)

def set_paragraph_format(para, alignment=None, line_spacing=1.0, space_after=0):
    if alignment:
        para.alignment = alignment
    para.paragraph_format.line_spacing = line_spacing
    para.paragraph_format.space_after = Pt(space_after)

def add_heading(doc, text, level=1, bold=True):
    para = doc.add_paragraph()
    set_paragraph_format(para, alignment=WD_ALIGN_PARAGRAPH.LEFT)
    para.paragraph_format.keep_with_next = True
    run = para.add_run(text)
    size = SIZE_CHAPTER if level == 1 else (SIZE_SECTION if level == 2 else SIZE_SUBSECTION)
    set_font(run, size_pt=size, bold=bold)
    number = text.split(".")[0]
    if level == 1 and number.isdigit():  # bookmark, so the index can find the heading's page
        start, end = OxmlElement('w:bookmarkStart'), OxmlElement('w:bookmarkEnd')
        start.set(qn('w:id'), number)
        start.set(qn('w:name'), f"sec{number}")
        end.set(qn('w:id'), number)
        run._element.addprevious(start)
        run._element.addnext(end)
    return para

def add_normal_para(doc, text, bold=False, italic=False):
    para = doc.add_paragraph()
    set_paragraph_format(para, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY)
    run = para.add_run(text)
    set_font(run, size_pt=SIZE_NORMAL, bold=bold)
    run.font.italic = italic
    return para

def add_centered_text(doc, text, size=SIZE_NORMAL, bold=False, italic=False, space_after=0):
    para = doc.add_paragraph()
    set_paragraph_format(para, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=space_after)
    run = para.add_run(text)
    set_font(run, size_pt=size, bold=bold)
    run.font.italic = italic
    return para

def add_page_numbers(doc):
    for section in doc.sections:
        footer = section.footer
        if footer.paragraphs:
            para = footer.paragraphs[0]
        else:
            para = footer.add_paragraph()
        set_paragraph_format(para, alignment=WD_ALIGN_PARAGRAPH.CENTER)
        run = para.add_run()
        fldChar1 = OxmlElement('w:fldChar')
        fldChar1.set(qn('w:fldCharType'), 'begin')
        run._element.append(fldChar1)
        run = para.add_run()
        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = "PAGE"
        run._element.append(instrText)
        run = para.add_run()
        fldChar2 = OxmlElement('w:fldChar')
        fldChar2.set(qn('w:fldCharType'), 'end')
        run._element.append(fldChar2)
        set_font(run, size_pt=10)

def add_image(doc, img_path, width_inches=None, height_inches=None):
    if not os.path.exists(img_path):
        add_centered_text(doc, f"[IMAGE MISSING: {img_path}]", size=10)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    if height_inches:
        run.add_picture(img_path, height=Inches(height_inches))
    elif width_inches:
        run.add_picture(img_path, width=Inches(width_inches))
    else:
        run.add_picture(img_path, width=Inches(5.0))
    doc.add_paragraph()

def add_db_table(doc, title, headers, rows):
    add_heading(doc, title, level=3)
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_font(hdr_cells[i].paragraphs[0].runs[0], size_pt=SIZE_TABLE, bold=True)
    for i, row_data in enumerate(rows):
        row_cells = table.rows[i+1].cells
        for j, val in enumerate(row_data):
            row_cells[j].text = str(val)
            set_font(row_cells[j].paragraphs[0].runs[0], size_pt=SIZE_TABLE)
    doc.add_paragraph("\n")

def create_report():
    doc = Document()
    
    # 1. COVER PAGE
    add_centered_text(doc, "Faculty of Computer Applications & Information Technology", size=14, bold=True)
    add_centered_text(doc, "Integrated MSc(IT) Programme", size=14, bold=True, space_after=20)
    add_centered_text(doc, "“Personalized Career Guidance System”", size=SIZE_MAIN_TITLE, bold=True, space_after=40)
    add_centered_text(doc, "Capstone Project Documentation", size=14, bold=True)
    add_centered_text(doc, "submitted for partial fulfillment of Semester – VIII", size=12, space_after=40)
    add_centered_text(doc, "By\nYash Modi (202201619010159)\nNitya Modi (2022016190100046)", size=12, space_after=60)
    
    table = doc.add_table(rows=1, cols=2)
    l_para = table.cell(0,0).paragraphs[0]
    set_font(l_para.add_run("External Guide\n(Guide Name)"), size_pt=11)
    r_para = table.cell(0,1).paragraphs[0]
    set_paragraph_format(r_para, alignment=WD_ALIGN_PARAGRAPH.RIGHT)
    set_font(r_para.add_run("Internal Guide\n(Prof. Name)"), size_pt=11)

    # 2. COMPANY CERTIFICATE
    doc.add_page_break()
    add_heading(doc, "2. COMPANY CERTIFICATE", level=1)
    cert_body = "This is to certify that Yash Modi and Nitya Modi have successfully developed 'CareerPilot: Personalized Career Guidance System', a web application built with FastAPI and React.js that suggests careers to students from their answers, using written matching rules. Their dedication to creating a tool that provides actionable career insights for students is commendable."
    add_normal_para(doc, cert_body)
    doc.add_paragraph("\n\n[PLACEHOLDER: COMPANY STAMP & SIGNATURE]\n\n").alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 3. COLLEGE CERTIFICATE
    doc.add_page_break()
    add_centered_text(doc, "Faculty of Computer Applications & Information Technology", size=14, bold=True)
    add_centered_text(doc, "Integrated MSc(IT) Programme", size=14, bold=True, space_after=30)
    add_heading(doc, "3. COLLEGE CERTIFICATE", level=1)
    cert_text = "This is to certify that Yash Modi (202201619010159) and Nitya Modi (2022016190100046) students of Semester – VIII Integrated MSc (IT) have successfully completed their Capstone project titled “Personalized Career Guidance System” for the academic year 2025-2026. This project was developed under the supervision of the Department of FCAIT."
    add_normal_para(doc, cert_text)
    doc.add_paragraph("\n\n(Head of Department)\t\t\t\t\t(Project Coordinator)").alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 4. ACKNOWLEDGEMENT
    doc.add_page_break()
    add_heading(doc, "4. ACKNOWLEDGEMENT", level=1)
    add_normal_para(doc, "We express our sincere gratitude to our internal guide (Prof. Name) and Dr. Tripti Dodiya, Dean of FCAIT, for their constant support. We are especially grateful for the technical resources provided to build this project with FastAPI and React.js. Finally, we thank our families and friends for their unwavering belief in our project.")

    # 5. INDEX
    doc.add_page_break()
    add_heading(doc, "5. INDEX", level=1)
    idx_sections = [
        ("6. UML Diagrams & System Analysis", "6"),
        ("7. State Chart Diagram", "7"),
        ("8. Sequence Diagrams", "9"),
        ("9. Data Dictionary / Data Sets", "12"),
        ("10. Screen Layouts", "14"),
        ("11. Sample Coding", "19"),
        ("12. Future Enhancements", "20"),
        ("13. Conclusion", "21"),
        ("14. Bibliography", "22")
    ]
    idx_table = doc.add_table(rows=1, cols=2)
    idx_table.width = Inches(6.0)
    hdr = idx_table.rows[0].cells
    hdr[0].text = "Section Details"; hdr[1].text = "Page No"
    for cell in hdr: 
        set_font(cell.paragraphs[0].runs[0], bold=True)
        set_paragraph_format(cell.paragraphs[0], alignment=WD_ALIGN_PARAGRAPH.LEFT if cell == hdr[0] else WD_ALIGN_PARAGRAPH.RIGHT)
    for name, pg in idx_sections:
        row = idx_table.add_row().cells
        row[0].text = name
        # A page field: after adding pictures, select all in Word and press F9 to update.
        field, run, value = OxmlElement('w:fldSimple'), OxmlElement('w:r'), OxmlElement('w:t')
        field.set(qn('w:instr'), f"PAGEREF sec{name.split('.')[0]} \\h")
        value.text = pg
        run.append(value)
        field.append(run)
        row[1].paragraphs[0]._p.append(field)
        set_paragraph_format(row[1].paragraphs[0], alignment=WD_ALIGN_PARAGRAPH.RIGHT)

    # 6. UML DIAGRAMS
    doc.add_page_break()
    add_heading(doc, "6. UML DIAGRAMS & SYSTEM ANALYSIS", level=1)

    # 6.1 Architecture
    add_heading(doc, "6.1 Architecture Diagram", level=2)
    add_normal_para(doc, "The system has three layers. The frontend (React.js, built with Vite) shows the screens. The backend (FastAPI) checks logins and input and runs the guidance engine, a set of written rules that compares a student's answers with 83 careers. The data is kept in SQLite by default; MySQL can be used instead, but it has not been tested on a real MySQL server. No machine learning model is used.")
    add_image(doc, "architecture_diagram.png", width_inches=4.5)

    # 6.2 Use Case
    add_heading(doc, "6.2 Use Case Diagram", level=2)
    add_normal_para(doc, "There are two roles. A student creates an account, accepts the privacy notice, takes the assessment, reads and compares the suggested careers, removes any that do not appeal, prints a plan, asks the career coach questions, reopens past results, and can change the password or delete the account. An admin sees all assessments and simple statistics, records a parent's consent, resets a student's password and deletes student accounts.")
    add_image(doc, "Diagrams/UseCaseDiagram as per maam.png", width_inches=4.5)

    # 6.3 Class
    add_heading(doc, "6.3 Class Diagram", level=2)
    add_normal_para(doc, "The main data classes are 'Profile' (the student's answers), 'Guidance' (the result), 'CareerMatch' (one suggested career with its reasons), 'Step' (one step of a plan), 'ChatMessage' and 'ChatResponse'. The backend checks every request against these classes.")
    add_image(doc, "Diagrams/CLASSDIAGRAM.png", width_inches=4.5)

    # 6.4 Activity
    add_heading(doc, "6.4 Activity Diagram", level=2)
    add_normal_para(doc, "A student signs up, logs in and accepts the privacy notice. A student under 18 waits until an admin records a parent's consent. The student then answers the assessment, receives six careers with reasons and a plan for each, and can ask the coach about them.")
    add_image(doc, "Diagrams/ACTIVITYDIAGRAM.png", width_inches=4.5)

    # 7. STATE CHART
    doc.add_page_break()
    add_heading(doc, "7. STATE CHART DIAGRAM", level=1)
    add_heading(doc, "7.1 Student Account State Flow", level=2)
    add_normal_para(doc, "A logged-in account is always in one of four states: it must choose a new password (after an admin reset), it must read the privacy notice, it is waiting for a parent's consent, or it is ready. Only a ready account can take the assessment, use the coach or see its history.")
    add_image(doc, "Diagrams/STATE1.png", height_inches=7.0)

    doc.add_page_break()
    add_heading(doc, "7.2 Result State Flow", level=2)
    add_normal_para(doc, "A new assessment creates a saved result. Marking a career 'Not for me', or bringing it back, recalculates the list and updates the same saved result. Retaking the assessment creates a new one, and the older results stay in the history.")
    add_image(doc, "Diagrams/STATE2.png", height_inches=7.0)

    # 8. SEQUENCE
    doc.add_page_break()
    add_heading(doc, "8. SEQUENCE DIAGRAMS", level=1)
    add_heading(doc, "8.1 Student Assessment Sequence", level=2)
    add_normal_para(doc, "When a student clicks 'See my careers', the website sends the answers to the backend. The backend checks the login and the answers, the guidance engine scores the careers, the top result and the full answers are saved, and six careers are sent back, usually in well under a second.")
    add_image(doc, "Diagrams/SEQ1.png", width_inches=5.5)

    doc.add_page_break()
    add_heading(doc, "8.2 Admin Authentication Sequence", level=2)
    add_normal_para(doc, "An admin enters a username, a password and the admin secret key. The backend limits repeated wrong attempts, checks all three and returns a signed login token, which is sent with every later request.")
    add_image(doc, "Diagrams/SEQ2.png", width_inches=5.5)

    doc.add_page_break()
    add_heading(doc, "8.3 'Not for me' Sequence", level=2)
    add_normal_para(doc, "When a student marks a career 'Not for me', the website sends the same answers again with that career excluded. The backend recalculates the list and updates the saved result. The answer changes only that student's list; the system does not learn from it.")
    add_image(doc, "Diagrams/SEQ3.png", width_inches=5.5)

    # 9. DATA DICTIONARY
    doc.add_page_break()
    add_heading(doc, "9. DATA DICTIONARY / DATA SETS", level=1)
    add_normal_para(doc, "The system stores its data in three tables. The 83 careers and the quiz questions are written in the program code, not in the database.")

    add_db_table(doc, "9.1 USERS TABLE", ["Field", "Type", "Description"], [
        ("id", "INTEGER", "Primary key"), ("username", "TEXT", "Login name, unique"), ("hashed_password", "TEXT", "Password in scrambled (hashed) form"),
        ("role", "TEXT", "student or counselor (admin)"), ("created_at", "TEXT", "When the account was made"),
        ("token_version", "INTEGER", "Changes with the password, ending old logins"), ("must_change_password", "INTEGER", "Set after an admin reset"),
        ("age_group", "TEXT", "Under 18, or 18 or older"), ("notice_version", "TEXT", "Privacy notice the student accepted"),
        ("notice_at", "TEXT", "When it was accepted"), ("parent_consent_at", "TEXT", "When a parent's consent was recorded"),
        ("parent_consent_by", "TEXT", "Admin who recorded it")
    ])
    add_db_table(doc, "9.2 RECOMMENDATIONS TABLE", ["Field", "Type", "Description"], [
        ("id", "INTEGER", "Primary key"), ("user_id", "INTEGER", "The student (users.id)"), ("name", "TEXT", "Name typed in the assessment"),
        ("academic_percentage", "REAL", "Marks, if given"), ("predicted_career", "TEXT", "Top suggested career"),
        ("match_score", "REAL", "How well it fits the answers, not a chance of success"), ("match_level", "TEXT", "Strong, Good or Possible"),
        ("full_json", "TEXT", "The full result"), ("profile_json", "TEXT", "All the answers"), ("created_at", "TEXT", "When it was saved"),
        ("interests, tech_skills, soft_skills, extracurriculars", "TEXT", "Left from the first version; not filled now")
    ])
    add_db_table(doc, "9.3 CHATS TABLE", ["Field", "Type", "Description"], [
        ("id", "INTEGER", "Primary key"), ("user_id", "INTEGER", "The student (users.id)"), ("session_id", "TEXT", "Groups one conversation"),
        ("message", "TEXT", "What the student asked"), ("response", "TEXT", "What the coach replied"), ("created_at", "TEXT", "When it was sent")
    ])

    # 10. SCREEN LAYOUTS
    doc.add_page_break()
    add_heading(doc, "10. SCREEN LAYOUTS", level=1)

    add_heading(doc, "10.1 User Side Screens", level=2)
    u_screens = [
        ("10.1.1 Registration", "A new student creates an account with a username and a password."),
        ("10.1.2 Login", "A student signs in with the username and password."),
        ("10.1.3 Privacy Notice", "Explains what is stored and why, and asks whether the student is under 18."),
        ("10.1.4 Assessment", "Questions about class and subjects, activities the student enjoys, strengths and goals."),
        ("10.1.5 Career Results", "Six careers, each with reasons, things to think about, a plan and official exam links."),
        ("10.1.6 Career Coach", "A chat tab that answers common questions using the student's own results. It follows written rules."),
        ("10.1.7 My Journey", "Past assessments and coach conversations.")
    ]
    for s_id, desc in u_screens:
        add_heading(doc, s_id, level=3)
        add_normal_para(doc, desc).paragraph_format.keep_with_next = True
        add_image(doc, f"screenshots/{s_id.split()[0]}.png", width_inches=5.2)

    add_heading(doc, "10.2 Admin Side Screens", level=2)
    a_screens = [
        ("10.2.1 Admin Login", "The login screen with the Admin role chosen, which also asks for the secret key."),
        ("10.2.2 Assessments and Statistics", "Every assessment taken by students, with search. The Statistics tab beside it shows the most common top careers and the date of the last backup."),
        ("10.2.3 Student Management", "Record parent consent, reset a password or delete a student's account.")
    ]
    for s_id, desc in a_screens:
        add_heading(doc, s_id, level=3)
        add_normal_para(doc, desc).paragraph_format.keep_with_next = True
        add_image(doc, f"screenshots/{s_id.split()[0]}.png", width_inches=5.2)

    # 11. SAMPLE CODING
    doc.add_page_break()
    add_heading(doc, "11. SAMPLE CODING", level=1)
    add_normal_para(doc, "This is the backend function that receives an assessment. It asks the guidance engine for careers and saves the result in the student's history.")
    code_text = """@app.post("/recommend", response_model=Guidance)
def recommend(profile: Profile,
              assessment_id: Optional[int] = Query(default=None, ge=1, le=2_147_483_647),
              current_user: dict = Depends(auth.get_ready_user)):
    guidance = get_guidance(profile)
    if guidance.is_valid:
        top = guidance.matches[0]
        result = (top.title, top.score, top.level,
                  guidance.model_dump_json(), profile.model_dump_json())
        if assessment_id is None:
            guidance.id = database.save_recommendation(
                current_user["id"], profile.name, profile.marks, *result)
        elif database.update_recommendation(assessment_id, current_user["id"], *result):
            guidance.id = assessment_id
        else:
            raise HTTPException(status_code=404,
                                detail="This result was not found in your history")
    return guidance"""
    p = doc.add_paragraph()
    run = p.add_run(code_text)
    set_font(run, font_name="Consolas", size_pt=9)

    add_normal_para(doc, "Each career's score is made of interests (50%), strengths (30%) and goals (20%). The score drops if the course is longer or costlier than the student wants, and the student's subjects or degree decide whether the way in is open. The same answers always give the same result.")

    # 12. FUTURE ENHANCEMENTS
    doc.add_page_break()
    add_heading(doc, "12. FUTURE ENHANCEMENTS", level=1)

    add_heading(doc, "12.1 Counselor-reviewed Career Data", level=2)
    add_normal_para(doc, "Pay and fee figures are rough estimates. A qualified counselor should check them and the admission rules, and repeat the check every year.")

    add_heading(doc, "12.2 A Validated Interest Quiz and a Real Trial", level=2)
    add_normal_para(doc, "The quiz was written for this project. It should be tested with real students and compared with an established interest inventory.")

    add_heading(doc, "12.3 More Languages", level=2)
    add_normal_para(doc, "The app works only in English. Hindi and Gujarati versions would reach more students.")

    add_heading(doc, "12.4 Job Listings and Courses", level=2)
    add_normal_para(doc, "The plan for each career could link to current job openings and suitable online courses.")

    # 13. CONCLUSION
    doc.add_page_break()
    add_heading(doc, "13. CONCLUSION", level=1)

    add_normal_para(doc, "CareerPilot helps a student in India, from Class 8 to after college, find careers worth exploring. It suggests six careers, explains why each one fits, says honestly when a route is closed, and gives a plan from the student's present class. It also has the safety features needed for student data: a privacy notice, parent consent for under-18s, a login limit, password reset, account deletion and daily backups.")

    add_normal_para(doc, "The project has 163 automated tests. It was also checked with 30 sample students: the rules were adjusted on 16, and on the other 14 a suitable career came first each time. The same author wrote the students, the expected careers and the rules, so this checks the logic and does not show how accurate the advice is for real students.")

    add_normal_para(doc, "The results are a starting point for a talk with a teacher or counselor, not a prediction of success. Before real students use the system, the career information needs expert review, the school needs to approve the privacy notice and consent form, and the system needs to be hosted.")

    # 14. BIBLIOGRAPHY
    doc.add_page_break()
    add_heading(doc, "14. BIBLIOGRAPHY", level=1)

    bib_items = [
        "1. Holland, J. L. (1997). Making Vocational Choices: A Theory of Vocational Personalities and Work Environments (3rd ed.). Psychological Assessment Resources.",
        "2. Nielsen, J. (1993). Usability Engineering. Academic Press.",
        "3. FastAPI documentation. https://fastapi.tiangolo.com",
        "4. Pydantic documentation. https://docs.pydantic.dev",
        "5. React documentation. https://react.dev",
        "6. Vite documentation. https://vite.dev",
        "7. SQLite documentation. https://sqlite.org/docs.html",
        "8. Indian Nursing Council, eligibility criteria. https://indiannursingcouncil.org/eligibility-criteria",
        "9. The Digital Personal Data Protection Act, 2023 (Government of India)."
    ]
    for item in bib_items:
        add_normal_para(doc, item)

    add_page_numbers(doc)
    doc.save("Final_Project_Report.docx")
    print("Report saved as Final_Project_Report.docx")

if __name__ == "__main__":
    create_report()

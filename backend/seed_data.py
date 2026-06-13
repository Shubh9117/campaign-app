"""Demo data seeder for AccrediFlow"""
import asyncio
import sys
sys.path.insert(0, '.')
from datetime import datetime


async def seed():
    from app.core.database import init_db
    from app.models.department import Department
    from app.models.program import Program, ProgramLevel
    from app.models.subject import Subject, SubjectType
    from app.models.course_outcome import CourseOutcome, BloomLevel
    from app.models.program_outcome import ProgramOutcome
    from app.models.program_specific_outcome import ProgramSpecificOutcome
    from app.models.user import User, UserRole
    from app.core.security import hash_password

    await init_db()

    inst_id = "ACCREDFLOW_INST_001"

    existing_program = await Program.find_one({"institution_id": inst_id})
    if existing_program:
        print("Demo data already fully seeded.")
        users = await User.find({"institution_id": inst_id, "is_deleted": False}).to_list()
        for u in users:
            print(f"  User: {u.email} ({u.role.value})")
        return

    now = datetime.utcnow()

    # Departments (use existing if already created)
    cse = await Department.find_one({"code": "CSE", "institution_id": inst_id})
    if not cse:
        cse = Department(name="Computer Science & Engineering", code="CSE",
                         short_name="CSE Dept", institution_id=inst_id,
                         is_active=True, created_at=now, updated_at=now)
        await cse.insert()

    ece = await Department.find_one({"code": "ECE", "institution_id": inst_id})
    if not ece:
        ece = Department(name="Electronics & Communication Engineering", code="ECE",
                         short_name="ECE Dept", institution_id=inst_id,
                         is_active=True, created_at=now, updated_at=now)
        await ece.insert()

    mech = await Department.find_one({"code": "MECH", "institution_id": inst_id})
    if not mech:
        mech = Department(name="Mechanical Engineering", code="MECH",
                          short_name="MECH Dept", institution_id=inst_id,
                          is_active=True, created_at=now, updated_at=now)
        await mech.insert()

    print(f"Departments ready: CSE ({cse.id}), ECE ({ece.id}), MECH ({mech.id})")

    # Programs
    btech_cse = Program(name="B.Tech Computer Science & Engineering",
                        short_name="B.Tech CSE", code="BTCSE",
                        level=ProgramLevel.UG, department_id=str(cse.id),
                        institution_id=inst_id, duration_years=4,
                        is_active=True, created_at=now, updated_at=now)
    await btech_cse.insert()

    mtech_cse = Program(name="M.Tech Computer Science & Engineering",
                        short_name="M.Tech CSE", code="MTCSE",
                        level=ProgramLevel.PG, department_id=str(cse.id),
                        institution_id=inst_id, duration_years=2,
                        is_active=True, created_at=now, updated_at=now)
    await mtech_cse.insert()

    btech_ece = Program(name="B.Tech Electronics & Communication Engineering",
                        short_name="B.Tech ECE", code="BTECE",
                        level=ProgramLevel.UG, department_id=str(ece.id),
                        institution_id=inst_id, duration_years=4,
                        is_active=True, created_at=now, updated_at=now)
    await btech_ece.insert()

    print(f"Created programs: BTCSE, MTCSE, BTECE")

    # Program Outcomes for BTCSE (NBA standard 12 POs)
    po_data = [
        ("PO1", 1, "Engineering Knowledge", "Apply knowledge of mathematics, science, engineering fundamentals and an engineering specialization to the solution of complex engineering problems."),
        ("PO2", 2, "Problem Analysis", "Identify, formulate, review research literature, and analyze complex engineering problems reaching substantiated conclusions using first principles of mathematics, natural sciences and engineering sciences."),
        ("PO3", 3, "Design/Development of Solutions", "Design solutions for complex engineering problems and design system components or processes that meet the specified needs with appropriate consideration for the public health and safety, and the cultural, societal, and environmental considerations."),
        ("PO4", 4, "Conduct Investigations of Complex Problems", "Use research-based knowledge and research methods including design of experiments, analysis and interpretation of data, and synthesis of the information to provide valid conclusions."),
        ("PO5", 5, "Modern Tool Usage", "Create, select, and apply appropriate techniques, resources, and modern engineering and IT tools including prediction and modeling to complex engineering activities with an understanding of the limitations."),
        ("PO6", 6, "The Engineer and Society", "Apply reasoning informed by the contextual knowledge to assess societal, health, safety, legal and cultural issues and the consequent responsibilities relevant to the professional engineering practice."),
        ("PO7", 7, "Environment and Sustainability", "Understand the impact of the professional engineering solutions in societal and environmental contexts, and demonstrate the knowledge of, and need for sustainable development."),
        ("PO8", 8, "Ethics", "Apply ethical principles and commit to professional ethics and responsibilities and norms of the engineering practice."),
        ("PO9", 9, "Individual and Team Work", "Function effectively as an individual, and as a member or leader in diverse teams, and in multidisciplinary settings."),
        ("PO10", 10, "Communication", "Communicate effectively on complex engineering activities with the engineering community and with society at large, such as, being able to comprehend and write effective reports and design documentation."),
        ("PO11", 11, "Project Management and Finance", "Demonstrate knowledge and understanding of the engineering and management principles and apply these to one's own work, as a member and leader in a team."),
        ("PO12", 12, "Life-long Learning", "Recognize the need for, and have the preparation and ability to engage in independent and life-long learning in the broadest context of technological change."),
    ]

    po_ids = []
    for code, number, title, desc in po_data:
        po = ProgramOutcome(program_id=str(btech_cse.id), institution_id=inst_id,
                            po_code=code, po_number=number, title=title, description=desc,
                            is_nba_standard=True, target_attainment=60.0,
                            is_active=True, created_at=now, updated_at=now)
        await po.insert()
        po_ids.append(str(po.id))

    # Update program with PO ids
    btech_cse.po_ids = po_ids
    await btech_cse.save()
    print(f"Created 12 POs for BTCSE")

    # PSOs for BTCSE
    pso_data = [
        ("PSO1", 1, "Software Development", "Apply systematic software engineering principles for professional software development, testing, maintenance, and quality assurance."),
        ("PSO2", 2, "Computational Foundations", "Understand and apply computational thinking, advanced data structures, algorithms, and theoretical foundations of computer science."),
        ("PSO3", 3, "Emerging Technologies", "Apply knowledge of emerging areas like Artificial Intelligence, Machine Learning, Cloud Computing, and Cybersecurity to develop innovative solutions."),
    ]

    pso_ids = []
    for code, number, title, desc in pso_data:
        pso = ProgramSpecificOutcome(program_id=str(btech_cse.id), institution_id=inst_id,
                                     pso_code=code, pso_number=number, title=title,
                                     description=desc, target_attainment=60.0,
                                     is_active=True, created_at=now, updated_at=now)
        await pso.insert()
        pso_ids.append(str(pso.id))

    btech_cse.pso_ids = pso_ids
    await btech_cse.save()
    print("Created 3 PSOs for BTCSE")

    # Subjects for BTCSE AY 2024-25
    academic_year = "2024-25"
    subjects_data = [
        ("CS301", "Data Structures and Algorithms", 3, 2, SubjectType.CORE, 4),
        ("CS302", "Object Oriented Programming", 3, 2, SubjectType.CORE, 3),
        ("CS401", "Database Management Systems", 4, 2, SubjectType.CORE, 4),
        ("CS402", "Computer Networks", 4, 2, SubjectType.CORE, 4),
        ("CS501", "Operating Systems", 5, 3, SubjectType.CORE, 4),
        ("CS601", "Machine Learning", 6, 3, SubjectType.ELECTIVE, 3),
        ("CS602", "Cloud Computing", 6, 3, SubjectType.ELECTIVE, 3),
        ("CS701", "Software Engineering", 7, 4, SubjectType.CORE, 4),
    ]

    created_subjects = []
    for code, name, sem, yr, stype, credits in subjects_data:
        subj = Subject(subject_code=code, name=name, program_id=str(btech_cse.id),
                       department_id=str(cse.id), institution_id=inst_id,
                       semester=sem, year=yr, academic_year=academic_year,
                       credits=credits, subject_type=stype,
                       is_active=True, created_at=now, updated_at=now)
        await subj.insert()
        created_subjects.append(subj)

    print(f"Created {len(created_subjects)} subjects for BTCSE {academic_year}")

    # COs for Data Structures (CS301)
    dsa = created_subjects[0]
    cos_data = [
        ("CO1", 1, "Understand fundamental data structures including arrays, linked lists, stacks, and queues.", BloomLevel.UNDERSTAND),
        ("CO2", 2, "Analyze time and space complexity of algorithms using Big-O notation.", BloomLevel.ANALYZE),
        ("CO3", 3, "Implement tree and graph data structures and their traversal algorithms.", BloomLevel.APPLY),
        ("CO4", 4, "Apply sorting and searching algorithms to solve real-world computational problems.", BloomLevel.APPLY),
        ("CO5", 5, "Design and implement efficient algorithmic solutions for complex engineering problems.", BloomLevel.CREATE),
    ]

    co_ids = []
    for code, number, desc, bloom in cos_data:
        co = CourseOutcome(subject_id=str(dsa.id), department_id=str(cse.id),
                           institution_id=inst_id, co_code=code, co_number=number,
                           description=desc, bloom_level=bloom,
                           is_active=True, created_at=now, updated_at=now)
        await co.insert()
        co_ids.append(str(co.id))

    dsa.co_ids = co_ids
    await dsa.save()
    print("Created 5 COs for CS301 (Data Structures)")

    # COs for DBMS (CS401)
    dbms = created_subjects[2]
    dbms_cos = [
        ("CO1", 1, "Understand relational database concepts, ER modeling, and normalization.", BloomLevel.UNDERSTAND),
        ("CO2", 2, "Write complex SQL queries including joins, subqueries, and transactions.", BloomLevel.APPLY),
        ("CO3", 3, "Design and implement a relational database schema for real-world applications.", BloomLevel.CREATE),
        ("CO4", 4, "Analyze query optimization techniques and indexing strategies.", BloomLevel.ANALYZE),
    ]

    dbms_co_ids = []
    for code, number, desc, bloom in dbms_cos:
        co = CourseOutcome(subject_id=str(dbms.id), department_id=str(cse.id),
                           institution_id=inst_id, co_code=code, co_number=number,
                           description=desc, bloom_level=bloom,
                           is_active=True, created_at=now, updated_at=now)
        await co.insert()
        dbms_co_ids.append(str(co.id))

    dbms.co_ids = dbms_co_ids
    await dbms.save()
    print("Created 4 COs for CS401 (Database Management Systems)")

    # Additional users
    users_to_create = [
        ("iqac@accredflow.com", "IQAC@123456", "IQAC Coordinator", UserRole.IQAC, None, None, "IQAC Coordinator"),
        ("hod.cse@accredflow.com", "HOD@123456", "Dr. K. Rajesh Kumar", UserRole.HOD, str(cse.id), None, "Associate Professor & HOD"),
        ("faculty1@accredflow.com", "Faculty@123456", "Dr. Priya Sharma", UserRole.FACULTY, str(cse.id), "EMP001", "Assistant Professor"),
        ("faculty2@accredflow.com", "Faculty@123456", "Mr. Arun Krishnan", UserRole.FACULTY, str(cse.id), "EMP002", "Assistant Professor"),
    ]

    for email, pwd, name, role, dept_id, emp_id, designation in users_to_create:
        existing_user = await User.find_one({"email": email})
        if not existing_user:
            u = User(email=email, password_hash=hash_password(pwd), full_name=name,
                     role=role, institution_id=inst_id, department_id=dept_id,
                     employee_id=emp_id, designation=designation,
                     is_active=True, is_deleted=False, email_verified=True,
                     login_count=0, failed_login_attempts=0,
                     created_at=now, updated_at=now)
            await u.insert()
            print(f"Created user: {email} / {pwd} ({role.value})")

    print("\n=== SEEDING COMPLETE ===")
    print("Credentials:")
    print("  Super Admin : admin@accredflow.com     / Admin@123456")
    print("  IQAC        : iqac@accredflow.com      / IQAC@123456")
    print("  HOD CSE     : hod.cse@accredflow.com   / HOD@123456")
    print("  Faculty 1   : faculty1@accredflow.com  / Faculty@123456")
    print("  Faculty 2   : faculty2@accredflow.com  / Faculty@123456")
    print("")
    print("Academic Data:")
    print("  Departments : CSE, ECE, MECH")
    print("  Programs    : BTCSE, MTCSE, BTECE")
    print("  POs         : 12 NBA-standard POs for BTCSE")
    print("  PSOs        : 3 PSOs for BTCSE")
    print("  Subjects    : 8 subjects for BTCSE 2024-25")
    print("  COs         : 5 COs for CS301, 4 COs for CS401")


asyncio.run(seed())

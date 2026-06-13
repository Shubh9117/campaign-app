"""
Academic data router — provides CO, PO, PSO, Subject and Student data.
Reads from local DB first; falls back to external Academic module API if configured.
"""
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser
from app.core.exceptions import http_not_found
from app.models.course_outcome import CourseOutcome
from app.models.subject import Subject

router = APIRouter(prefix="/academic", tags=["Academic Data"])


@router.get("/subjects", status_code=status.HTTP_200_OK)
async def list_subjects(
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
    semester: Optional[int] = None,
    program_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
):
    from app.models.user import UserRole

    query: dict = {"institution_id": current_user.institution_id, "is_deleted": False}

    if current_user.role == UserRole.FACULTY and not faculty_id:
        query["faculty_id"] = str(current_user.id)
    elif faculty_id:
        query["faculty_id"] = faculty_id

    if academic_year:
        query["academic_year"] = academic_year
    if semester:
        query["semester"] = semester
    if program_id:
        query["program_id"] = program_id

    skip = (page - 1) * per_page
    total = await Subject.find(query).count()
    subjects = await Subject.find(query).skip(skip).limit(per_page).to_list()

    return {
        "success": True,
        "data": [_subject_to_dict(s) for s in subjects],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.get("/subjects/{subject_id}", status_code=status.HTTP_200_OK)
async def get_subject(subject_id: str, current_user: CurrentUser):
    from bson import ObjectId
    subject = await Subject.get(ObjectId(subject_id))
    if not subject or subject.is_deleted:
        raise http_not_found("Subject")
    return {"success": True, "data": _subject_to_dict(subject)}


@router.get("/subjects/{subject_id}/cos", status_code=status.HTTP_200_OK)
async def get_subject_cos(subject_id: str, current_user: CurrentUser):
    cos = await CourseOutcome.find(
        {"subject_id": subject_id, "is_deleted": False, "is_active": True}
    ).sort([("co_number", 1)]).to_list()
    return {"success": True, "data": [_co_to_dict(c) for c in cos]}


@router.post("/subjects/{subject_id}/cos", status_code=status.HTTP_201_CREATED)
async def create_co(subject_id: str, current_user: FacultyUser, body: dict):
    from bson import ObjectId
    subject = await Subject.get(ObjectId(subject_id))
    if not subject or subject.is_deleted:
        raise http_not_found("Subject")

    co = CourseOutcome(
        subject_id=subject_id,
        department_id=subject.department_id,
        institution_id=current_user.institution_id,
        co_code=body["co_code"],
        co_number=body["co_number"],
        description=body["description"],
        bloom_level=body.get("bloom_level"),
    )
    await co.insert()

    if str(co.id) not in subject.co_ids:
        subject.co_ids.append(str(co.id))
        await subject.save()

    return {"success": True, "message": "CO created", "data": _co_to_dict(co)}


@router.get("/programs/{program_id}/pos", status_code=status.HTTP_200_OK)
async def get_program_pos(program_id: str, current_user: CurrentUser):
    from app.models.program_outcome import ProgramOutcome
    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("po_number", 1)]).to_list()
    return {
        "success": True,
        "data": [
            {
                "id": str(p.id),
                "po_code": p.po_code,
                "po_number": p.po_number,
                "title": p.title,
                "description": p.description,
                "target_attainment": p.target_attainment,
            }
            for p in pos
        ],
    }


@router.get("/programs/{program_id}/psos", status_code=status.HTTP_200_OK)
async def get_program_psos(program_id: str, current_user: CurrentUser):
    from app.models.program_specific_outcome import ProgramSpecificOutcome
    psos = await ProgramSpecificOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("pso_number", 1)]).to_list()
    return {
        "success": True,
        "data": [
            {
                "id": str(p.id),
                "pso_code": p.pso_code,
                "pso_number": p.pso_number,
                "title": p.title,
                "description": p.description,
                "target_attainment": p.target_attainment,
            }
            for p in psos
        ],
    }


@router.get("/students", status_code=status.HTTP_200_OK)
async def list_students(
    current_user: FacultyUser,
    program_id: Optional[str] = None,
    department_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(100, ge=1, le=500),
):
    from app.models.user import User, UserRole

    query: dict = {
        "institution_id": current_user.institution_id,
        "role": UserRole.STUDENT,
        "is_active": True,
        "is_deleted": False,
    }
    if program_id:
        query["program_id"] = program_id
    if department_id:
        query["department_id"] = department_id

    skip = (page - 1) * per_page
    total = await User.find(query).count()
    students = await User.find(query).skip(skip).limit(per_page).to_list()

    return {
        "success": True,
        "data": [
            {
                "id": str(s.id),
                "email": s.email,
                "full_name": s.full_name,
                "roll_number": s.roll_number,
                "program_id": s.program_id,
                "department_id": s.department_id,
            }
            for s in students
        ],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.get("/faculty", status_code=status.HTTP_200_OK)
async def list_faculty(
    current_user: HODUser,
    department_id: Optional[str] = None,
):
    from app.models.user import User, UserRole

    dept = department_id or current_user.department_id
    faculty_list = await User.find(
        {
            "institution_id": current_user.institution_id,
            "role": UserRole.FACULTY,
            "department_id": dept,
            "is_active": True,
            "is_deleted": False,
        }
    ).to_list()

    return {
        "success": True,
        "data": [
            {
                "id": str(f.id),
                "email": f.email,
                "full_name": f.full_name,
                "employee_id": f.employee_id,
                "designation": f.designation,
            }
            for f in faculty_list
        ],
    }


@router.post("/co-po-mapping", status_code=status.HTTP_201_CREATED)
async def set_co_po_mapping(current_user: FacultyUser, body: dict):
    from app.models.co_po_mapping import COPOMapping
    from datetime import datetime

    subject_id = body["subject_id"]
    academic_year = body["academic_year"]

    existing = await COPOMapping.find_one(
        {"subject_id": subject_id, "academic_year": academic_year}
    )
    if existing:
        existing.mapping_matrix = body["mapping_matrix"]
        existing.updated_at = datetime.utcnow()
        await existing.save()
        return {"success": True, "message": "CO-PO mapping updated"}

    mapping = COPOMapping(
        subject_id=subject_id,
        program_id=body["program_id"],
        institution_id=current_user.institution_id,
        academic_year=academic_year,
        mapping_matrix=body["mapping_matrix"],
        created_by=str(current_user.id),
    )
    await mapping.insert()
    return {"success": True, "message": "CO-PO mapping created"}


@router.get("/co-po-mapping/{subject_id}", status_code=status.HTTP_200_OK)
async def get_co_po_mapping(
    subject_id: str,
    current_user: CurrentUser,
    academic_year: Optional[str] = None,
):
    from app.models.co_po_mapping import COPOMapping

    query: dict = {"subject_id": subject_id}
    if academic_year:
        query["academic_year"] = academic_year

    mapping = await COPOMapping.find_one(query)
    if not mapping:
        return {"success": True, "data": None}
    return {
        "success": True,
        "data": {
            "id": str(mapping.id),
            "subject_id": mapping.subject_id,
            "academic_year": mapping.academic_year,
            "mapping_matrix": mapping.mapping_matrix,
        },
    }


def _subject_to_dict(s: Subject) -> dict:
    return {
        "id": str(s.id),
        "subject_code": s.subject_code,
        "name": s.name,
        "credits": s.credits,
        "semester": s.semester,
        "year": s.year,
        "subject_type": s.subject_type,
        "academic_year": s.academic_year,
        "section": s.section,
        "faculty_id": s.faculty_id,
        "program_id": s.program_id,
        "department_id": s.department_id,
    }


def _co_to_dict(c: CourseOutcome) -> dict:
    return {
        "id": str(c.id),
        "subject_id": c.subject_id,
        "co_code": c.co_code,
        "co_number": c.co_number,
        "description": c.description,
        "bloom_level": c.bloom_level,
        "po_mapping": c.po_mapping,
        "pso_mapping": c.pso_mapping,
    }

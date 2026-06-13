from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import AdminUser, CurrentUser
from app.core.exceptions import AlreadyExistsError, http_not_found
from app.models.department import Department

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_departments(
    current_user: CurrentUser,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
):
    skip = (page - 1) * per_page
    query = {"institution_id": current_user.institution_id, "is_deleted": False}
    total = await Department.find(query).count()
    depts = await Department.find(query).skip(skip).limit(per_page).to_list()

    return {
        "success": True,
        "data": [_dept_to_dict(d) for d in depts],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_department(current_user: AdminUser, body: dict):
    existing = await Department.find_one(
        {"institution_id": current_user.institution_id, "code": body["code"], "is_deleted": False}
    )
    if existing:
        raise AlreadyExistsError("Department with this code")

    dept = Department(
        institution_id=current_user.institution_id,
        name=body["name"],
        code=body["code"].upper(),
        short_name=body.get("short_name"),
        contact_email=body.get("contact_email"),
    )
    await dept.insert()
    return {"success": True, "message": "Department created", "data": _dept_to_dict(dept)}


@router.get("/{dept_id}", status_code=status.HTTP_200_OK)
async def get_department(dept_id: str, current_user: CurrentUser):
    from bson import ObjectId

    dept = await Department.get(ObjectId(dept_id))
    if not dept or dept.is_deleted:
        raise http_not_found("Department")
    return {"success": True, "data": _dept_to_dict(dept)}


@router.put("/{dept_id}", status_code=status.HTTP_200_OK)
async def update_department(dept_id: str, current_user: AdminUser, body: dict):
    from bson import ObjectId

    dept = await Department.get(ObjectId(dept_id))
    if not dept or dept.is_deleted:
        raise http_not_found("Department")

    for key in ("name", "short_name", "contact_email", "hod_id", "accreditation"):
        if key in body:
            setattr(dept, key, body[key])
    dept.updated_at = datetime.utcnow()
    await dept.save()
    return {"success": True, "message": "Department updated", "data": _dept_to_dict(dept)}


def _dept_to_dict(d: Department) -> dict:
    return {
        "id": str(d.id),
        "institution_id": d.institution_id,
        "name": d.name,
        "code": d.code,
        "short_name": d.short_name,
        "hod_id": d.hod_id,
        "contact_email": d.contact_email,
        "accreditation": d.accreditation,
        "is_active": d.is_active,
        "created_at": d.created_at.isoformat(),
    }

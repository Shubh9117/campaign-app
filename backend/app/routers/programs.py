from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import AdminUser, CurrentUser, HODUser
from app.core.exceptions import AlreadyExistsError, http_not_found
from app.models.program import Program
from app.models.program_outcome import ProgramOutcome
from app.models.program_specific_outcome import ProgramSpecificOutcome

router = APIRouter(prefix="/programs", tags=["Programs"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_programs(
    current_user: CurrentUser,
    department_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(50, ge=1, le=100),
):
    query: dict = {"institution_id": current_user.institution_id, "is_deleted": False}
    if department_id:
        query["department_id"] = department_id
    elif current_user.department_id:
        query["department_id"] = current_user.department_id

    skip = (page - 1) * per_page
    total = await Program.find(query).count()
    programs = await Program.find(query).skip(skip).limit(per_page).to_list()
    return {
        "success": True,
        "data": [_prog_to_dict(p) for p in programs],
        "meta": {"page": page, "per_page": per_page, "total": total},
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_program(current_user: AdminUser, body: dict):
    existing = await Program.find_one(
        {"institution_id": current_user.institution_id, "code": body["code"], "is_deleted": False}
    )
    if existing:
        raise AlreadyExistsError("Program with this code")

    prog = Program(
        department_id=body["department_id"],
        institution_id=current_user.institution_id,
        name=body["name"],
        short_name=body.get("short_name", body["name"]),
        code=body["code"].upper(),
        level=body.get("level", "UG"),
        duration_years=body.get("duration_years", 4),
    )
    await prog.insert()
    return {"success": True, "message": "Program created", "data": _prog_to_dict(prog)}


@router.get("/{program_id}", status_code=status.HTTP_200_OK)
async def get_program(program_id: str, current_user: CurrentUser):
    from bson import ObjectId
    prog = await Program.get(ObjectId(program_id))
    if not prog or prog.is_deleted:
        raise http_not_found("Program")
    return {"success": True, "data": _prog_to_dict(prog)}


@router.get("/{program_id}/outcomes", status_code=status.HTTP_200_OK)
async def get_program_outcomes(program_id: str, current_user: CurrentUser):
    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("po_number", 1)]).to_list()

    psos = await ProgramSpecificOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("pso_number", 1)]).to_list()

    return {
        "success": True,
        "data": {
            "program_id": program_id,
            "pos": [_po_to_dict(p) for p in pos],
            "psos": [_pso_to_dict(p) for p in psos],
        },
    }


@router.get("/{program_id}/pos", status_code=status.HTTP_200_OK)
async def get_program_pos(program_id: str, current_user: CurrentUser):
    pos = await ProgramOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("po_number", 1)]).to_list()
    return {"success": True, "data": [_po_to_dict(p) for p in pos]}


@router.post("/{program_id}/pos", status_code=status.HTTP_201_CREATED)
async def create_po(program_id: str, current_user: HODUser, body: dict):
    po = ProgramOutcome(
        program_id=program_id,
        institution_id=current_user.institution_id,
        po_code=body["po_code"],
        po_number=body["po_number"],
        title=body["title"],
        description=body["description"],
        target_attainment=body.get("target_attainment", 60.0),
    )
    await po.insert()

    # Add to program's po_ids
    from bson import ObjectId
    prog = await Program.get(ObjectId(program_id))
    if prog:
        if str(po.id) not in prog.po_ids:
            prog.po_ids.append(str(po.id))
            await prog.save()

    return {"success": True, "message": "PO created", "data": _po_to_dict(po)}


@router.get("/{program_id}/psos", status_code=status.HTTP_200_OK)
async def get_program_psos(program_id: str, current_user: CurrentUser):
    psos = await ProgramSpecificOutcome.find(
        {"program_id": program_id, "is_deleted": False, "is_active": True}
    ).sort([("pso_number", 1)]).to_list()
    return {"success": True, "data": [_pso_to_dict(p) for p in psos]}


@router.post("/{program_id}/psos", status_code=status.HTTP_201_CREATED)
async def create_pso(program_id: str, current_user: HODUser, body: dict):
    pso = ProgramSpecificOutcome(
        program_id=program_id,
        institution_id=current_user.institution_id,
        pso_code=body["pso_code"],
        pso_number=body["pso_number"],
        title=body["title"],
        description=body["description"],
        target_attainment=body.get("target_attainment", 60.0),
    )
    await pso.insert()
    return {"success": True, "message": "PSO created", "data": _pso_to_dict(pso)}


@router.get("/departments/{dept_id}/programs", status_code=status.HTTP_200_OK)
async def get_dept_programs(dept_id: str, current_user: CurrentUser):
    programs = await Program.find(
        {"department_id": dept_id, "is_deleted": False}
    ).to_list()
    return {"success": True, "data": [_prog_to_dict(p) for p in programs]}


def _prog_to_dict(p: Program) -> dict:
    return {
        "id": str(p.id),
        "department_id": p.department_id,
        "name": p.name,
        "short_name": p.short_name,
        "code": p.code,
        "level": p.level,
        "duration_years": p.duration_years,
        "program_vision": p.program_vision,
        "is_active": p.is_active,
        "created_at": p.created_at.isoformat(),
    }


def _po_to_dict(p: ProgramOutcome) -> dict:
    return {
        "id": str(p.id),
        "program_id": p.program_id,
        "po_code": p.po_code,
        "po_number": p.po_number,
        "title": p.title,
        "description": p.description,
        "is_nba_standard": p.is_nba_standard,
        "target_attainment": p.target_attainment,
    }


def _pso_to_dict(p: ProgramSpecificOutcome) -> dict:
    return {
        "id": str(p.id),
        "program_id": p.program_id,
        "pso_code": p.pso_code,
        "pso_number": p.pso_number,
        "title": p.title,
        "description": p.description,
        "target_attainment": p.target_attainment,
    }

from typing import Optional

from fastapi import APIRouter, Query, status

from app.core.dependencies import CurrentUser, FacultyUser, HODUser
from app.models.feedback_template import FeedbackType
from app.schemas.template import TemplateCreate, TemplateUpdate
from app.services import template_service
from app.utils.pagination import build_meta

router = APIRouter(prefix="/templates", tags=["Feedback Templates"])


@router.get("", status_code=status.HTTP_200_OK)
async def list_templates(
    current_user: CurrentUser,
    feedback_type: Optional[FeedbackType] = None,
    department_id: Optional[str] = None,
    include_system: bool = True,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
):
    items, total = await template_service.list_templates(
        institution_id=current_user.institution_id,
        department_id=department_id,
        feedback_type=feedback_type,
        include_system=include_system,
        page=page,
        per_page=per_page,
    )
    return {
        "success": True,
        "data": [_template_to_dict(t) for t in items],
        "meta": build_meta(page, per_page, total),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_template(current_user: FacultyUser, body: TemplateCreate):
    template = await template_service.create_template(
        body=body,
        created_by=str(current_user.id),
        institution_id=current_user.institution_id,
    )
    return {"success": True, "message": "Template created", "data": _template_to_dict(template)}


@router.get("/system", status_code=status.HTTP_200_OK)
async def list_system_templates(current_user: CurrentUser):
    items, total = await template_service.list_templates(
        institution_id=current_user.institution_id,
        include_system=True,
        page=1,
        per_page=100,
    )
    system_only = [t for t in items if t.is_system_template]
    return {"success": True, "data": [_template_to_dict(t) for t in system_only]}


@router.get("/by-type/{feedback_type}", status_code=status.HTTP_200_OK)
async def list_templates_by_type(
    feedback_type: FeedbackType,
    current_user: CurrentUser,
):
    items, total = await template_service.list_templates(
        institution_id=current_user.institution_id,
        feedback_type=feedback_type,
        include_system=True,
        page=1,
        per_page=50,
    )
    return {"success": True, "data": [_template_to_dict(t) for t in items]}


@router.get("/{template_id}", status_code=status.HTTP_200_OK)
async def get_template(template_id: str, current_user: CurrentUser):
    template = await template_service.get_template(template_id)
    return {"success": True, "data": _template_to_dict(template)}


@router.put("/{template_id}", status_code=status.HTTP_200_OK)
async def update_template(
    template_id: str,
    current_user: CurrentUser,
    body: TemplateUpdate,
):
    template = await template_service.update_template(template_id, body, current_user)
    return {"success": True, "message": "Template updated", "data": _template_to_dict(template)}


@router.delete("/{template_id}", status_code=status.HTTP_200_OK)
async def delete_template(template_id: str, current_user: CurrentUser):
    await template_service.delete_template(template_id, current_user)
    return {"success": True, "message": "Template deleted"}


@router.post("/{template_id}/clone", status_code=status.HTTP_201_CREATED)
async def clone_template(
    template_id: str,
    current_user: CurrentUser,
    body: dict,
):
    template = await template_service.clone_template(
        template_id=template_id,
        new_name=body.get("name", "Cloned Template"),
        created_by=str(current_user.id),
        institution_id=current_user.institution_id,
        department_id=body.get("department_id"),
    )
    return {"success": True, "message": "Template cloned", "data": _template_to_dict(template)}


@router.post("/{template_id}/preview", status_code=status.HTTP_200_OK)
async def preview_template(template_id: str, current_user: CurrentUser, body: dict):
    template = await template_service.get_template(template_id)
    return {
        "success": True,
        "data": {
            "template_id": str(template.id),
            "name": template.name,
            "feedback_type": template.feedback_type,
            "sections": template.sections,
            "settings": template.settings,
            "note": "CO/PO questions will be populated when campaign is created with a subject/program.",
        },
    }


def _template_to_dict(t) -> dict:
    return {
        "id": str(t.id),
        "name": t.name,
        "description": t.description,
        "feedback_type": t.feedback_type,
        "sections": t.sections,
        "settings": t.settings,
        "department_id": t.department_id,
        "is_system_template": t.is_system_template,
        "is_active": t.is_active,
        "created_by": t.created_by,
        "created_at": t.created_at.isoformat(),
        "updated_at": t.updated_at.isoformat(),
    }

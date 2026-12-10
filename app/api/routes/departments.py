from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.routes.courses import DatabaseSession
from app.models import Department, Faculty
from app.schemas.department import DepartmentCreate, DepartmentResponse

router = APIRouter(tags=["Departments"])


@router.post(
    "/departments",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_department(
    data: DepartmentCreate,
    # user: CurrentUser,
    db: DatabaseSession,
) -> Department:
    # if user.role not in {UserRole.ADMIN, UserRole.FACULTY_ADMIN}:
    #     raise HTTPException(status_code=403, detail="Insufficient permissions")

    faculty = db.get(Faculty, data.faculty_id)

    if faculty is None:
        raise HTTPException(status_code=404, detail="Faculty not found")
    #
    # if (
    #     user.role == UserRole.FACULTY_ADMIN
    #     and user.faculty_id != faculty.id
    # ):
    #     raise HTTPException(status_code=403, detail="Outside your faculty")

    department = Department(**data.model_dump())
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


@router.get(
    "/departments",
    response_model=list[DepartmentResponse],
)
def list_departments(
    # user: CurrentUser,
    db: DatabaseSession,
) -> list[Department]:
    statement = select(Department).order_by(Department.id)
    departments = list(db.scalars(statement).all())

    # if user.role == UserRole.ADMIN:
    #     return departments
    #
    # if user.role == UserRole.FACULTY_ADMIN:
    #     return [
    #         item for item in departments
    #         if item.faculty_id == user.faculty_id
    #     ]
    #
    # if user.department_id is not None:
    #     return [
    #         item for item in departments
    #         if item.id == user.department_id
    #     ]

    return departments

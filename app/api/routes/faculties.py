from fastapi import APIRouter, status
from sqlalchemy import select

from app.api.routes.courses import DatabaseSession
from app.models import Faculty
from app.schemas.faculty import FacultyCreate, FacultyResponse

router = APIRouter(tags=["faculty"])


@router.post(
    "/faculties",
    response_model=FacultyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_faculty(
    data: FacultyCreate,
    # user: CurrentUser,
    db: DatabaseSession,
) -> Faculty:
    # if user.role != UserRole.ADMIN:
    #     raise HTTPException(status_code=403, detail="Admin role required")

    faculty = Faculty(**data.model_dump())
    db.add(faculty)
    db.commit()
    db.refresh(faculty)
    return faculty


@router.get("/faculties", response_model=list[FacultyResponse])
def list_faculties(
    # user: CurrentUser,
    db: DatabaseSession,
) -> list[Faculty]:
    statement = select(Faculty).order_by(Faculty.id)
    faculties = list(db.scalars(statement).all())

    # if user.role == UserRole.ADMIN:
    #     return faculties
    #
    # if user.role == UserRole.FACULTY_ADMIN:
    #     return [item for item in faculties if item.id == user.faculty_id]
    #
    # if user.faculty_id is not None:
    #     return [item for item in faculties if item.id == user.faculty_id]

    return faculties

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.course import CourseCreate, CourseResponse, CourseUpdate
from app.services import course as course_service

router = APIRouter(prefix="/courses", tags=["Courses"])

DatabaseSession = Annotated[
    Session,
    Depends(get_db),
]


@router.post(
    "/",
    response_model=CourseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_course(
    data: CourseCreate,
    db: DatabaseSession,
) -> CourseResponse:
    return CourseResponse.model_validate(course_service.create_course(db, data))


@router.get("/", response_model=list[CourseResponse])
def get_courses(
    db: DatabaseSession,
) -> list[CourseResponse]:
    return [
        CourseResponse.model_validate(course)
        for course in course_service.get_courses(db)
    ]


@router.get("/{course_id}", response_model=CourseResponse)
def get_course(
    course_id: int,
    db: DatabaseSession,
) -> CourseResponse:
    course = course_service.get_course(db, course_id)

    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return CourseResponse.model_validate(course)


@router.patch("/{course_id}", response_model=CourseResponse)
def update_course(
    course_id: int,
    data: CourseUpdate,
    db: DatabaseSession,
) -> CourseResponse:
    course = course_service.update_course(db, course_id, data)

    if course is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

    return CourseResponse.model_validate(course)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: int,
    db: DatabaseSession,
) -> None:
    if not course_service.delete_course(db, course_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found",
        )

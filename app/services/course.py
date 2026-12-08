from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate
from sqlalchemy import select
from sqlalchemy.orm import Session


def create_course(db: Session, data: CourseCreate) -> Course:
    course = Course(
        department_id=data.department_id,
        title=data.title,
        description=data.description,
    )

    db.add(course)
    db.commit()
    db.refresh(course)

    return course


def get_course(db: Session, course_id: int) -> Course | None:
    return db.get(Course, course_id)


def get_courses(db: Session) -> list[Course]:
    statement = select(Course).order_by(Course.id)
    return list(db.scalars(statement).all())


def update_course(
    db: Session,
    course_id: int,
    data: CourseUpdate,
) -> Course | None:
    course = get_course(db, course_id)

    if course is None:
        return None

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(course, field, value)

    db.commit()
    db.refresh(course)

    return course


def delete_course(db: Session, course_id: int) -> bool:
    course = get_course(db, course_id)

    if course is None:
        return False

    db.delete(course)
    db.commit()

    return True

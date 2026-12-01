from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate
from app.services.course import (
    create_course,
    delete_course,
    get_course,
    get_courses,
    update_course,
)
from sqlalchemy.orm import Session


def test_create_course(db_session: Session) -> None:
    data = CourseCreate(
        title="Python",
        description="Python course",
    )

    course = create_course(db_session, data)

    assert course.id is not None
    assert course.title == "Python"


def test_get_course(db_session: Session) -> None:
    course = Course(title="Python", description="Test")
    db_session.add(course)
    db_session.commit()

    result = get_course(db_session, course.id)

    assert result is not None
    assert result.title == "Python"


def test_get_missing_course(db_session: Session) -> None:
    assert get_course(db_session, 999) is None


def test_get_courses(db_session: Session) -> None:
    db_session.add_all(
        [
            Course(title="Python", description=""),
            Course(title="FastAPI", description=""),
        ]
    )
    db_session.commit()

    courses = get_courses(db_session)

    assert len(courses) == 2


def test_update_course(db_session: Session) -> None:
    course = Course(title="Python", description="")
    db_session.add(course)
    db_session.commit()

    result = update_course(
        db_session,
        course.id,
        CourseUpdate(title="Advanced Python"),
    )

    assert result is not None
    assert result.title == "Advanced Python"


def test_update_missing_course(db_session: Session) -> None:
    result = update_course(
        db_session,
        999,
        CourseUpdate(title="Python"),
    )

    assert result is None


def test_delete_course(db_session: Session) -> None:
    course = Course(title="Python", description="")
    db_session.add(course)
    db_session.commit()

    assert delete_course(db_session, course.id) is True
    assert get_course(db_session, course.id) is None


def test_delete_missing_course(db_session: Session) -> None:
    assert delete_course(db_session, 999) is False

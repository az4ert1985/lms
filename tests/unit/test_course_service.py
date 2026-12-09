from unittest.mock import MagicMock

from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate
from app.services.course import (
    create_course,
    delete_course,
    get_course,
    get_courses,
    update_course,
)


def test_create_course(mock_db: MagicMock) -> None:
    data = CourseCreate(
        department_id=1,
        title="Python",
        description="Python course",
    )

    course = create_course(mock_db, data)

    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(course)

    added_course = mock_db.add.call_args.args[0]

    assert isinstance(added_course, Course)
    assert added_course.title == "Python"
    assert added_course.description == "Python course"
    assert added_course.department_id == 1


def test_get_course(mock_db: MagicMock) -> None:
    expected_course = MagicMock(spec=Course)
    mock_db.get.return_value = expected_course

    result = get_course(mock_db, 1)

    mock_db.get.assert_called_once_with(Course, 1)
    assert result is expected_course


def test_get_missing_course(mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    result = get_course(mock_db, 999)

    mock_db.get.assert_called_once_with(Course, 999)
    assert result is None


def test_get_courses(mock_db: MagicMock) -> None:
    expected_courses = [
        MagicMock(spec=Course),
        MagicMock(spec=Course),
    ]

    mock_scalars = MagicMock()
    mock_scalars.all.return_value = expected_courses
    mock_db.scalars.return_value = mock_scalars

    result = get_courses(mock_db)

    mock_db.scalars.assert_called_once()
    mock_scalars.all.assert_called_once_with()

    statement = mock_db.scalars.call_args.args[0]

    assert statement is not None
    assert result == expected_courses


def test_update_course(mock_db: MagicMock) -> None:
    course = MagicMock(spec=Course)
    course.title = "Python"
    course.description = "Python course"

    mock_db.get.return_value = course

    data = CourseUpdate(title="Advanced Python")

    result = update_course(mock_db, 1, data)

    mock_db.get.assert_called_once_with(Course, 1)
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(course)

    assert result is course
    assert course.title == "Advanced Python"
    assert course.description == "Python course"


def test_update_missing_course(mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    result = update_course(
        mock_db,
        999,
        CourseUpdate(title="Python"),
    )

    mock_db.get.assert_called_once_with(Course, 999)
    mock_db.commit.assert_not_called()
    mock_db.refresh.assert_not_called()

    assert result is None


def test_delete_course(mock_db: MagicMock) -> None:
    course = MagicMock(spec=Course)
    mock_db.get.return_value = course

    result = delete_course(mock_db, 1)

    mock_db.get.assert_called_once_with(Course, 1)
    mock_db.delete.assert_called_once_with(course)
    mock_db.commit.assert_called_once()

    assert result is True


def test_delete_missing_course(mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    result = delete_course(mock_db, 999)

    mock_db.get.assert_called_once_with(Course, 999)
    mock_db.delete.assert_not_called()
    mock_db.commit.assert_not_called()

    assert result is False

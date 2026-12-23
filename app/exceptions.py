class DomainError(Exception):
    """Base class for business-rule violations."""


class UserNotFoundError(DomainError):
    def __init__(self, identifier: int | str) -> None:
        self.identifier = identifier
        super().__init__(f"User {identifier!r} was not found")


class UserAlreadyExistsError(DomainError):
    def __init__(self, email: str) -> None:
        self.email = email
        super().__init__(f"User with email {email} already exists")

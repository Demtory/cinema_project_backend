from enum import Enum

from fastapi import HTTPException, status


class ErrorCode(str, Enum):
    VALIDATION_ERROR = "VALIDATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    CONFLICT = "CONFLICT"
    HTTP_ERROR = "HTTP_ERROR"
    INTERNAL_SERVER_ERROR = "INTERNAL_SERVER_ERROR"
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"

    USER_NOT_FOUND = "USER_NOT_FOUND"
    EMAIL_ALREADY_EXISTS = "EMAIL_ALREADY_EXISTS"
    USERNAME_ALREADY_EXISTS = "USERNAME_ALREADY_EXISTS"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    INVALID_TOKEN = "INVALID_TOKEN"
    REFRESH_TOKEN_REVOKED = "REFRESH_TOKEN_REVOKED"

    MOVIE_NOT_FOUND = "MOVIE_NOT_FOUND"

    SESSION_NOT_FOUND = "SESSION_NOT_FOUND"
    SESSION_TIME_CONFLICT = "SESSION_TIME_CONFLICT"
    INVALID_SEATS_COUNT = "INVALID_SEATS_COUNT"
    INVALID_DATE_RANGE = "INVALID_DATE_RANGE"

    TICKET_NOT_FOUND = "TICKET_NOT_FOUND"
    SEAT_ALREADY_BOOKED = "SEAT_ALREADY_BOOKED"
    INVALID_SEAT_NUMBER = "INVALID_SEAT_NUMBER"
    SESSION_ALREADY_STARTED = "SESSION_ALREADY_STARTED"
    TICKET_ALREADY_CANCELLED = "TICKET_ALREADY_CANCELLED"


class AppException(HTTPException):
    def __init__(
        self,
        status_code: int,
        error_code: ErrorCode,
        message: str,
        field: str | None = None,
        details: dict | None = None,
        headers: dict[str, str] | None = None,
    ):
        super().__init__(
            status_code=status_code,
            headers=headers,
            detail={
                "code": error_code.value,
                "message": message,
                "field": field,
                "details": details or {},
            },
        )


class UserNotFoundException(AppException):
    def __init__(self, user_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.USER_NOT_FOUND,
            message=f"Пользователь с id {user_id} не найден",
            details={"user_id": user_id},
        )


class EmailAlreadyExistsException(AppException):
    def __init__(self, email: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.EMAIL_ALREADY_EXISTS,
            message="Пользователь с таким email уже зарегистрирован",
            field="email",
            details={"email": email},
        )


class UsernameAlreadyExistsException(AppException):
    def __init__(self, username: str):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.USERNAME_ALREADY_EXISTS,
            message="Пользователь с таким username уже зарегистрирован",
            field="username",
            details={"username": username},
        )


class InvalidCredentialsException(AppException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_CREDENTIALS,
            message="Неверный логин или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )


class TokenExpiredException(AppException):
    def __init__(self, message: str = "Срок действия токена истёк"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.TOKEN_EXPIRED,
            message=message,
            headers={"WWW-Authenticate": "Bearer"},
        )


class InvalidTokenException(AppException):
    def __init__(self, message: str = "Невалидный токен"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_TOKEN,
            message=message,
            headers={"WWW-Authenticate": "Bearer"},
        )


class RefreshTokenRevokedException(AppException):
    def __init__(self, message: str = "Refresh-токен уже отозван"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.REFRESH_TOKEN_REVOKED,
            message=message,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenException(AppException):
    def __init__(self, message: str = "Недостаточно прав"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=ErrorCode.FORBIDDEN,
            message=message,
        )


class MovieNotFoundException(AppException):
    def __init__(self, movie_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.MOVIE_NOT_FOUND,
            message=f"Фильм с id {movie_id} не найден",
            details={"movie_id": movie_id},
        )


class SessionNotFoundException(AppException):
    def __init__(self, session_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.SESSION_NOT_FOUND,
            message=f"Сеанс с id {session_id} не найден",
            details={"session_id": session_id},
        )


class SessionTimeConflictException(AppException):
    def __init__(self, hall_name: str, conflict_session_id: int):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.SESSION_TIME_CONFLICT,
            message=f"Зал '{hall_name}' занят в это время (пересечение с сеансом id={conflict_session_id})",
            field="start_time",
            details={"hall_name": hall_name, "conflict_session_id": conflict_session_id},
        )


class InvalidSeatsCountException(AppException):
    def __init__(self, requested_seats: int, max_booked_seat: int):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.INVALID_SEATS_COUNT,
            message=f"Нельзя уменьшить число мест до {requested_seats}: уже занято место {max_booked_seat}",
            field="total_seats",
            details={"requested_seats": requested_seats, "max_booked_seat": max_booked_seat},
        )


class InvalidDateRangeException(AppException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.INVALID_DATE_RANGE,
            message="date_from не может быть позже date_to",
            field="date_from",
        )


class TicketNotFoundException(AppException):
    def __init__(self, ticket_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.TICKET_NOT_FOUND,
            message=f"Билет с id {ticket_id} не найден",
            details={"ticket_id": ticket_id},
        )


class SeatAlreadyBookedException(AppException):
    def __init__(self, session_id: int, seat_number: int):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.SEAT_ALREADY_BOOKED,
            message=f"Место {seat_number} на сеанс {session_id} уже занято",
            field="seat_number",
            details={"session_id": session_id, "seat_number": seat_number},
        )


class InvalidSeatNumberException(AppException):
    def __init__(self, seat_number: int, total_seats: int):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.INVALID_SEAT_NUMBER,
            message=f"Место должно быть в диапазоне от 1 до {total_seats}",
            field="seat_number",
            details={"seat_number": seat_number, "total_seats": total_seats},
        )


class SessionAlreadyStartedException(AppException):
    def __init__(self, session_id: int, message: str = "Сеанс уже начался"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.SESSION_ALREADY_STARTED,
            message=message,
            details={"session_id": session_id},
        )


class TicketAlreadyCancelledException(AppException):
    def __init__(self, ticket_id: int):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.TICKET_ALREADY_CANCELLED,
            message="Билет уже отменён",
            field="status",
            details={"ticket_id": ticket_id},
        )

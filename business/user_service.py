from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import assert_never
from uuid import uuid4

from auth.auth import hash_password, hash_session_token
from business.entities import User
from business.results import (
    LoginResult,
    RegisterResult,
    SetPasswordResult,
    Success,
    TooManyRegistrations,
    UserNotFound,
    UserResult,
)
from persistence.user import UserRepository


@dataclass
class UserService:
    repository: UserRepository

    def find_user_by_email(self, user_email: str) -> UserResult:
        return self.repository.get_user_by_email(email=user_email)

    def get_login_candidate(self, user_email: str) -> LoginResult:
        return self.repository.get_login_candidate(
            email=user_email,
            failed_login_cutoff=datetime.now(UTC) - timedelta(hours=1),
        )

    def add_failed_login(self, user_id: str) -> None:
        failure_time = datetime.now(UTC)
        self.repository.add_failed_login(user_id=user_id, failure_time=failure_time)

    def set_user_password(
        self, user_email: str, new_password: str
    ) -> SetPasswordResult:
        result = self.repository.get_user_by_email(email=user_email)
        match result:
            case User(id=id, email=email):
                self.repository.delete_all_sessions(user_id=id)
                self.repository.set_user_password(
                    user_email=email, new_hash=hash_password(password=new_password)
                )
                return Success()
            case UserNotFound():
                return result
            case _:
                assert_never(result)

    def delete_all_sessions(self, user_id: str) -> None:
        self.repository.delete_all_sessions(user_id=user_id)

    def find_user_by_active_session(
        self, token: str, current_time: datetime
    ) -> UserResult:
        return self.repository.get_user_from_active_session(
            token_hash=hash_session_token(token), current_time=current_time
        )

    def create_session(
        self, token_hash: str, user_id: str, expires_at: datetime
    ) -> None:
        self.repository.create_session(
            token_hash=token_hash, user_id=user_id, expires_at=expires_at
        )

    def register_user(self, user_email: str, password_hash: str) -> RegisterResult:
        now = datetime.now(UTC)
        hour_ago = now - timedelta(hours=1)
        num_accounts_registered_in_last_hour = (
            self.repository.count_accounts_registered_after(point=hour_ago)
        )

        if num_accounts_registered_in_last_hour > 10:
            return TooManyRegistrations()

        user_id = str(uuid4())

        return self.repository.register_user(
            id=user_id,
            email=user_email,
            password_hash=password_hash,
            created_at=now,
        )

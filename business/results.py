from business.entities import LoginCandidate, User


class TooManyRegistrations: ...


class UserNotFound: ...


class UserAlreadyExists: ...


class Success: ...


type SetPasswordResult = Success | UserNotFound

type LoginResult = LoginCandidate | UserNotFound

type RegisterResult = User | UserAlreadyExists | TooManyRegistrations

type PersistRegistrationResult = User | UserAlreadyExists

type UserResult = User | UserNotFound

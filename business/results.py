from business.entities import LoginCandidate, User
from business.podcast import Episode

# Common


class Success: ...


# User


class TooManyRegistrations: ...


class UserNotFound: ...


class UserAlreadyExists: ...


type SetPasswordResult = Success | UserNotFound

type LoginResult = LoginCandidate | UserNotFound

type RegisterResult = User | UserAlreadyExists | TooManyRegistrations

type PersistRegistrationResult = User | UserAlreadyExists

type UserResult = User | UserNotFound


# Podcast


class SubscriptionAlreadyExists: ...


class EpisodeNotFound: ...


type SubscribeResult = Success | SubscriptionAlreadyExists

type EpisodeResult = Episode | EpisodeNotFound

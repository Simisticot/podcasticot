import sqlite3
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pytest

from business.entities import User
from business.podcast import EpisodeAssets
from business.podcast_service import PodcastService
from business.rss import FakeRssParser, PodcastImport
from business.user_service import UserService
from persistence.migration import migrate
from persistence.podcast import SqlitePodcastRepository
from persistence.user import SqliteUserRepository


class EpisodeAssetFactory:
    @classmethod
    def build(
        cls,
        title: str | None = None,
        published_date: datetime | None = None,
        download_link: str | None = None,
        description: str | None = None,
        length: int | None = None,
    ) -> EpisodeAssets:
        if description is None:
            description = "test_description"
        if published_date is None:
            published_date = datetime(day=1, month=1, year=2025, hour=12)
        if download_link is None:
            download_link = "test_download_link"
        if title is None:
            title = "test title"
        if length is None:
            length = 60 * 60 * 2
        return EpisodeAssets(
            title=title,
            description=description,
            download_link=download_link,
            published_date=published_date,
            length=length,
        )


def podcast_import_factory(
    assets: tuple[EpisodeAssets, ...] = (),
    title: str = "cool podcast title",
    cover_art_url: str = "fake cover url",
) -> PodcastImport:
    return PodcastImport(
        title=title,
        episode_assets=assets,
        cover_art_url=cover_art_url,
    )


@pytest.fixture
def service_factory(db_connection: sqlite3.Connection) -> Callable[..., PodcastService]:
    def factory(
        rss_feed_podcasts: dict[str, PodcastImport] | None = None,
    ) -> PodcastService:
        if rss_feed_podcasts is None:
            rss_feed_podcasts = {}
        return PodcastService(
            repository=SqlitePodcastRepository(connection=db_connection),
            rss_parser=FakeRssParser(imports=rss_feed_podcasts),
        )

    return factory


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "podcasticot_test.db"


@pytest.fixture
def db_connection(db_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(db_path)
    migrate(connection)
    return connection


@pytest.fixture
def service(service_factory: Callable[..., PodcastService]) -> PodcastService:
    return service_factory()


@pytest.fixture
def user_service(db_connection: sqlite3.Connection) -> UserService:
    return UserService(repository=SqliteUserRepository(connection=db_connection))


@pytest.fixture
def alice(user_service: UserService) -> User:
    alice = user_service.register_user(
        password_hash="fake_hash", user_email="alice@example.com"
    )
    assert isinstance(alice, User)
    return alice


@pytest.fixture
def bob(user_service: UserService) -> User:
    bob = user_service.register_user(
        password_hash="fake_hash", user_email="bob@example.com"
    )
    assert isinstance(bob, User)
    return bob

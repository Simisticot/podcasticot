import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import assert_never
from uuid import uuid4

from business.podcast import Episode, Feed, PlayInfo
from business.results import EpisodeNotFound, EpisodeResult, SubscribeResult
from business.rss import RssParser
from persistence.podcast import PodcastRepository

logger = logging.getLogger(__name__)


@dataclass
class PodcastService:
    repository: PodcastRepository
    rss_parser: RssParser

    def get_user_home_feed(
        self,
        user_id: str,
        page: int,
        feed_id: str | None = None,
        search: str | None = None,
        chronological: bool = False,
        include_finished: bool | None = False,
    ) -> list[PlayInfo]:
        logger.info("fetching home feed")
        return self.repository.get_user_home_feed(
            user_id=user_id,
            number_of_episodes=10,
            page=page,
            search=search,
            include_finished=include_finished,
            chronological=chronological,
            feed_id=feed_id,
        )

    def subscribe_user_to_podcast(self, user_id: str, feed_url: str) -> SubscribeResult:
        podcast = self.rss_parser.import_feed(feed_url)
        feed_id = str(uuid4())
        self.repository.save_episodes(feed_id=feed_id, episodes=podcast.episode_assets)
        self.repository.save_podcast_feed(
            feed_id=feed_id,
            feed_url=feed_url,
            cover_art_url=podcast.cover_art_url,
            title=podcast.title,
        )
        return self.repository.subscribe(user_id=user_id, feed_id=feed_id)

    def get_episode(self, episode_id: str, user_id: str) -> EpisodeResult:
        return self.repository.get_episode(episode_id=episode_id, user_id=user_id)

    def update_current_play_time(
        self, episode_id: str, user_id: str, seconds: int
    ) -> None:
        self.repository.set_current_time(
            episode_id=episode_id,
            user_id=user_id,
            seconds=seconds,
            time=datetime.now(UTC),
        )

    def update_user_feeds(self, user_id: str) -> None:
        feeds = self.repository.get_user_subscribed_feeds(user_id)
        self._update_feeds(feeds)

    def _update_feeds(self, feeds: list[Feed]) -> None:
        for feed in feeds:
            podcast = self.rss_parser.import_feed(feed_url=feed.url)
            latest_episode_result = self.repository.get_latest_episode(feed_id=feed.id)
            match latest_episode_result:
                case EpisodeNotFound():
                    # couldn't find latest so assume all episodes are new
                    new_episode_assets = podcast.episode_assets
                case Episode():
                    new_episode_assets = tuple(
                        episode
                        for episode in podcast.episode_assets
                        if episode.published_date
                        > latest_episode_result.assets.published_date
                    )
                case _:
                    assert_never(latest_episode_result)

            self.repository.save_episodes(feed_id=feed.id, episodes=new_episode_assets)

            self.repository.update_links(podcast.episode_assets, feed.id)
            self.repository.update_lengths(podcast.episode_assets, feed.id)

            if (
                feed.cover_art_url != podcast.cover_art_url
                or feed.title != podcast.title
            ):
                self.repository.update_podcast_feed(
                    title=podcast.title,
                    cover_art_url=podcast.cover_art_url,
                    feed_url=feed.url,
                    feed_id=feed.id,
                )

    def update_all_feeds(self) -> None:
        feeds = self.repository.get_all_feeds()
        self._update_feeds(feeds)

    def get_latest_listen_play_info(self, user_id: str) -> PlayInfo | None:
        return self.repository.get_latest_listen_play_info(user_id)

    def get_user_subscribed_feeds(self, user_id: str) -> list[Feed]:
        return self.repository.get_user_subscribed_feeds(user_id)

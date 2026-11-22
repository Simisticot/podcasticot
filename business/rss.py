import logging
from abc import abstractmethod
from dataclasses import dataclass
from typing import Protocol

import feedparser

from business.podcast import EpisodeAssets, NoAudio

logger = logging.getLogger(__name__)


@dataclass
class PodcastImport:
    title: str
    cover_art_url: str
    episode_assets: tuple[EpisodeAssets, ...]


class RssParser(Protocol):
    @abstractmethod
    def import_feed(self, feed_url: str) -> PodcastImport: ...


class FeedParserRssParser(RssParser):
    def import_feed(self, feed_url: str) -> PodcastImport:
        feed = feedparser.parse(feed_url)
        assets: list[EpisodeAssets] = []
        number_of_eps = len(feed["entries"])
        logger.info("started feed import")
        for i, entry in enumerate(feed["entries"]):
            try:
                assets.append(EpisodeAssets.from_feed_entry(entry))
            except NoAudio:
                continue
            logger.info(f"finished loading episode {i} out of {number_of_eps}")

        return PodcastImport(
            title=feed.feed.title or "missing podcast title",  # type: ignore
            cover_art_url=feed.feed.image["href"] or "missing cover art url",  # type: ignore
            episode_assets=tuple(assets),
        )


@dataclass
class FakeRssParser(RssParser):
    imports: dict[str, PodcastImport]

    def import_feed(self, feed_url: str) -> PodcastImport:
        podcast_import = self.imports.get(feed_url)
        if podcast_import is None:
            raise RuntimeError("No assets for this url")

        return podcast_import

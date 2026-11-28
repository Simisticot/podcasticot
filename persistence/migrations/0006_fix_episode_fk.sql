begin;

create table episode_new (
	episode_id text not null primary key,
	title text,
	description text,
	download_link text,
	published_date integer not null,
	feed_id text not null,
	length integer,
	foreign key (feed_id) references podcast_feed(id)
);

insert into episode_new (episode_id, title, description, download_link, published_date, feed_id, length)
select episode_id, title, description, download_link, published_date, feed_id, length
from episode;

drop table episode;

alter table episode_new rename to episode;

commit;

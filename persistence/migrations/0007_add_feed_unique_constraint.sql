begin;
create temp table if not exists keeper as select feed_url, min(id) as keeper_id from podcast_feed group by feed_url;

insert or ignore into subscription (user_id, feed_id)
select s.user_id, k.keeper_id
from subscription s
join podcast_feed f on f.id = s.feed_id
join keeper k on k.feed_url = f.feed_url
where s.feed_id != k.keeper_id;

delete from previous_listen where episode_id in ( select episode_id from episode where feed_id not in (select keeper_id from keeper));
delete from subscription where feed_id not in (select keeper_id from keeper);
delete from episode where feed_id not in (select keeper_id from keeper);
delete from podcast_feed where id not in (select keeper_id from keeper);

drop table keeper;

create unique index if not exists unique_podcast_feed_url on podcast_feed(feed_url);

commit;

# CBScripts - Example SQL for pulling data from the database

```sql
SELECT
i.id as issue_id,
i.issue,
i.volume,
s.title as series,
p.image as page_number,
p.width,
p.height,
p.size as size_bytes,
p.path,
p.type,
p.hash
FROM pages p
INNER JOIN issues i ON p.issue_id = i.id
INNER JOIN series s ON i.series_id = s.id
WHERE i.id = 1
ORDER BY p.image;
```

## 2 - List issues for series

Removed the day, month and year values from the query as null has been converted to "NA" in the database.

```sql
SELECT
s.id as series_id,
s.title as series_title,
i.id as issue_id,
i.issue,
i.volume,
i.year,
i.page_count,
i.is_duplicate,
p.name as publisher_name,
i.web
FROM series s
INNER JOIN issues i ON s.id = i.series_id
LEFT JOIN publishers p ON i.publisher_id = p.id
WHERE s.title = 'X-Men'
ORDER BY i.volume, i.issue;
```

## 3 - Pull Summary of all data

```sql
SELECT
s.title as series_title,
i.issue,
i.volume,
i.year,
COUNT(DISTINCT p.id) as total_pages,
COUNT(DISTINCT ip.person_id) as total_people,
COUNT(DISTINCT ic.character_id) as total_characters,
COUNT(DISTINCT ig.genre_id) as total_genres,
COUNT(DISTINCT il.location_id) as total_locations,
pub.name as publisher,
i.is_duplicate,
i.page_count,
i.age_rating,
i.is_manga,
i.is_black_and_white
FROM series s
INNER JOIN issues i ON s.id = i.series_id
LEFT JOIN publishers pub ON i.publisher_id = pub.id
LEFT JOIN pages p ON i.id = p.issue_id
LEFT JOIN issue_people ip ON i.id = ip.issue_id
LEFT JOIN issues_characters ic ON i.id = ic.issue_id
LEFT JOIN issues_genres ig ON i.id = ig.issue_id
LEFT JOIN issues_locations il ON i.id = il.issue_id
GROUP BY s.id, s.title, i.id, i.issue, i.volume, i.year, i.page_count, i.age_rating, i.is_manga, i.is_black_and_white, pub.name, i.is_duplicate
ORDER BY s.title, i.volume, i.issue;

```

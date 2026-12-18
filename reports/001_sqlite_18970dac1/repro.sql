CREATE TABLE outer_t (id INTEGER PRIMARY KEY, score INTEGER NOT NULL, uid INTEGER NOT NULL);
CREATE TABLE inner_t (id INTEGER PRIMARY KEY, score INTEGER NOT NULL, uid INTEGER NOT NULL, flag INTEGER NOT NULL);

WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x < 60000)
INSERT INTO outer_t(id, score, uid)
SELECT x, 0, ((x * 37) % 2000) + 1 FROM cnt;

WITH RECURSIVE cnt(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM cnt WHERE x < 35000)
INSERT INTO inner_t(id, score, uid, flag)
SELECT
    x,
    CASE WHEN x % 10 = 0 THEN (x % 50) + 1 ELSE 0 END,
    CASE WHEN x <= 17500 THEN ((x * 7919) % 50) + 1 ELSE ((x * 7919) % 1950) + 51 END,
    CASE WHEN x % 7 = 0 THEN 1 ELSE 0 END
FROM cnt;

CREATE INDEX idx_inner_uid ON inner_t(uid);
ANALYZE;

EXPLAIN QUERY PLAN
SELECT COUNT(*)
FROM outer_t o
JOIN inner_t i ON i.uid = o.uid
WHERE i.score = 0 AND i.flag = 1;

SELECT COUNT(*)
FROM outer_t o
JOIN inner_t i ON i.uid = o.uid
WHERE i.score = 0 AND i.flag = 1;

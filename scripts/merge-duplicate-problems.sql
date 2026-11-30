-- Merge duplicate problems in an EXISTING database (PostgreSQL / Neon).
--
-- The seed no longer contains these copies, but the seeder only ever adds problems, so a database that already has them keeps them.
-- This moves everything users did on a duplicate (submissions, bookmarks, notes, drafts, votes, list items, comments, solution posts)
-- to the problem that is kept, then deletes the duplicate. Nothing is lost.
--
-- Run it once, in a single transaction. It is safe to run again (it does nothing when the duplicates are already gone).
-- Take a backup first (in Neon: create a branch of the database).

BEGIN;

CREATE TEMP TABLE dup_map (dup_slug text, keep_slug text) ON COMMIT DROP;
INSERT INTO dup_map (dup_slug, keep_slug) VALUES
    ('three-sum',                       '3sum'),
    ('3sum-count',                      '3sum'),
    ('four-sum',                        '4sum'),
    ('4sum-count',                      '4sum'),
    ('combination-sum-count',           'combination-sum'),
    ('0-1-knapsack',                    'zero-one-knapsack'),
    ('minimum-sum-partition',           'minimum-subset-sum-difference'),
    ('count-subsequences-with-sum-k',   'count-subsets-with-sum'),
    ('minimum-window-substring-length', 'minimum-window-substring');

-- only pairs where both problems exist
CREATE TEMP TABLE id_map ON COMMIT DROP AS
    SELECT d.id AS dup_id, k.id AS keep_id
    FROM dup_map m
    JOIN problems d ON d.slug = m.dup_slug
    JOIN problems k ON k.slug = m.keep_slug;

-- Tables with a unique key: if the user already has a row on the kept problem, drop the duplicate's row, then move the rest.
DELETE FROM bookmarks b USING id_map m
 WHERE b.problem_id = m.dup_id
   AND EXISTS (SELECT 1 FROM bookmarks x WHERE x.client_id = b.client_id AND x.problem_id = m.keep_id);
UPDATE bookmarks b SET problem_id = m.keep_id FROM id_map m WHERE b.problem_id = m.dup_id;

DELETE FROM problem_votes v USING id_map m
 WHERE v.problem_id = m.dup_id
   AND EXISTS (SELECT 1 FROM problem_votes x WHERE x.client_id = v.client_id AND x.problem_id = m.keep_id);
UPDATE problem_votes v SET problem_id = m.keep_id FROM id_map m WHERE v.problem_id = m.dup_id;

DELETE FROM problem_notes n USING id_map m
 WHERE n.problem_id = m.dup_id
   AND EXISTS (SELECT 1 FROM problem_notes x WHERE x.client_id = n.client_id AND x.problem_id = m.keep_id);
UPDATE problem_notes n SET problem_id = m.keep_id FROM id_map m WHERE n.problem_id = m.dup_id;

DELETE FROM code_drafts c USING id_map m
 WHERE c.problem_id = m.dup_id
   AND EXISTS (SELECT 1 FROM code_drafts x WHERE x.client_id = c.client_id AND x.language = c.language AND x.problem_id = m.keep_id);
UPDATE code_drafts c SET problem_id = m.keep_id FROM id_map m WHERE c.problem_id = m.dup_id;

DELETE FROM problem_list_items i USING id_map m
 WHERE i.problem_id = m.dup_id
   AND EXISTS (SELECT 1 FROM problem_list_items x WHERE x.list_id = i.list_id AND x.problem_id = m.keep_id);
UPDATE problem_list_items i SET problem_id = m.keep_id FROM id_map m WHERE i.problem_id = m.dup_id;

-- Tables with no unique key on the problem: just move the rows.
UPDATE submissions s     SET problem_id = m.keep_id FROM id_map m WHERE s.problem_id = m.dup_id;
UPDATE comments c        SET problem_id = m.keep_id FROM id_map m WHERE c.problem_id = m.dup_id;
UPDATE solution_posts p  SET problem_id = m.keep_id FROM id_map m WHERE p.problem_id = m.dup_id;

-- Rows that really belong to the duplicate problem itself, then the duplicate.
DELETE FROM test_cases t   USING id_map m WHERE t.problem_id = m.dup_id;
DELETE FROM problem_tags t USING id_map m WHERE t.problem_id = m.dup_id;
DELETE FROM problems p     USING id_map m WHERE p.id = m.dup_id;

-- The kept problems must carry the sheet tags of the copies they replaced (the seeder adds these itself on the next start,
-- this just makes the result right immediately).
INSERT INTO problem_tags (problem_id, tag)
SELECT k.id, t.tag
FROM (VALUES
    ('3sum','striver-sde'), ('3sum','striver-a2z'), ('3sum','magic-50'),
    ('4sum','striver-sde'), ('4sum','striver-a2z'),
    ('combination-sum','striver-sde'), ('combination-sum','striver-a2z'), ('combination-sum','magic-50'),
    ('zero-one-knapsack','striver-sde'), ('zero-one-knapsack','striver-a2z'),
    ('minimum-subset-sum-difference','striver-sde'), ('minimum-subset-sum-difference','striver-a2z'),
    ('count-subsets-with-sum','striver-a2z'),
    ('minimum-window-substring','striver-sde'), ('minimum-window-substring','striver-a2z'), ('minimum-window-substring','magic-50')
) AS t(slug, tag)
JOIN problems k ON k.slug = t.slug
WHERE NOT EXISTS (SELECT 1 FROM problem_tags x WHERE x.problem_id = k.id AND x.tag = t.tag);

-- Check: this must return no rows.
SELECT slug FROM problems
 WHERE slug IN ('three-sum','3sum-count','four-sum','4sum-count','combination-sum-count','0-1-knapsack',
                'minimum-sum-partition','count-subsequences-with-sum-k','minimum-window-substring-length');

COMMIT;

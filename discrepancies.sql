-- Check cardinality before comparing values. A duplicate has no unique counterpart.
WITH target_counts AS (
    SELECT id, count(*) AS copies FROM target GROUP BY id
), findings AS (
    SELECT s.id, 'missing_in_target' AS issue, 0 AS target_copies
    FROM source s LEFT JOIN target_counts t ON t.id = s.id
    WHERE t.id IS NULL
    UNION ALL
    SELECT t.id, 'unexpected_in_target', t.copies
    FROM target_counts t LEFT JOIN source s ON s.id = t.id
    WHERE s.id IS NULL
    UNION ALL
    SELECT id, 'duplicate_in_target', copies FROM target_counts WHERE copies > 1
    UNION ALL
    SELECT s.id, 'amount_changed', 1
    FROM source s JOIN target t USING (id) JOIN target_counts c USING (id)
    WHERE c.copies = 1 AND s.cents <> t.cents
    UNION ALL
    SELECT s.id, 'account_changed', 1
    FROM source s JOIN target t USING (id) JOIN target_counts c USING (id)
    WHERE c.copies = 1 AND s.account <> t.account
)
SELECT id AS transaction_id, issue, target_copies FROM findings ORDER BY id, issue;

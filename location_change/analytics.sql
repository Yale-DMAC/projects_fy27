SELECT
   0 s_0,
   "Physical Items"."Holdings Details"."Holdings ID" s_1
FROM "Physical Items"
WHERE
("Location"."Location Code" IN ('beints', 'beintsa', 'beintsg', 'beintso', 'beintsw', 'beinwa', 'beinycal', 'beinycgl', 'beinosb', 'beingen', 'lsfbeigr', 'lsfbeior', 'lsfbeiar', 'lsfbeiwr'))
ORDER BY 2 ASC NULLS FIRST

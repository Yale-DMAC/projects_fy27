SELECT CONCAT('repositories/', ao.repo_id, '/archival_objects/', ao.id ) as URI
, CONCAT('https://archives.yale.edu/repositories/', ao.repo_id, '/archival_objects/', ao.id ) as AAY_URL
, ao.title as title
, r.title as collection_title
, JSON_UNQUOTE(JSON_EXTRACT(r.identifier, '$[0]')) AS call_number
, JSON_UNQUOTE(JSON_EXTRACT(CAST(n.notes AS CHAR CHARACTER SET utf8), '$.type')) as note_type
, JSON_UNQUOTE(JSON_EXTRACT(CAST(n.notes AS CHAR CHARACTER SET utf8), '$.subnotes[0].content')) as note_text
, '' as edited_note
, '' as deleted
, ''  as Existence_and_Location_of_Copies_Note
FROM archival_object ao 
LEFT JOIN resource r on r.id = ao.root_record_id 
LEFT JOIN note n on n.archival_object_id = ao.id
WHERE JSON_UNQUOTE(JSON_EXTRACT(CAST(n.notes AS CHAR CHARACTER SET utf8), '$.subnotes[0].content')) LIKE 'Patrons must use film%'
OR JSON_UNQUOTE(JSON_EXTRACT(CAST(n.notes AS CHAR CHARACTER SET utf8), '$.subnotes[0].content')) LIKE 'Patrons must use HM%'
OR JSON_UNQUOTE(JSON_EXTRACT(CAST(n.notes AS CHAR CHARACTER SET utf8), '$.subnotes[0].content')) LIKE '%Patrons must use microfilm%'
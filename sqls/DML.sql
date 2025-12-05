-- Project: Japanese Shrine Database
-- Purpose: To organize and represent relationships between shrines, spirits, myths, and festivals in Japan.
-- Authors: Joshua Wallace, Yasuhiro Kume, and Scott Li
-- Group Number: 22
-- This file defines th edata manipulation queries.

-- -----------------------------------------------------
-- Prefectures
-- -----------------------------------------------------
-- Create a Prefecture (/prefectures/new)
INSERT INTO Prefectures (
  name
) VALUES (
  :prefectureNameInput
)
;
-- Read All Prefectures (/prefectures)
SELECT
  p.prefecture_id,
  p.name
FROM Prefectures as p
ORDER BY p.prefecture_id
;
-- Search Prefectures (/prefectures?name=prefectureNameInput)
SELECT
  p.prefecture_id,
  p.name
FROM Prefectures as p
WHERE p.name LIKE :prefectureNameInput
ORDER BY p.prefecture_id
;
-- Update a Prefecture (/prefectures/:prefectureIdInput/edit)
UPDATE Prefectures
SET name = :prefectureNameInput
WHERE prefecture_id = :prefectureIdInput
;
-- Delete a Prefecture (/prefectures/:prefectureIdInput/delete)
DELETE FROM Prefectures
WHERE prefecture_id = :prefectureIdInput
;

-- -----------------------------------------------------
-- Shrines
-- -----------------------------------------------------
-- Create a Shrine (/shrines/new)
INSERT INTO Shrines (
  name,
  founding_year,
  prefecture_id
) VALUES (
  :shrineNameInput,
  :shrineFoundingYearInput,
  :shrinePrefectureIdInput
)
;

-- Read All Shrines (/shrines)
SELECT
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
  , GROUP_CONCAT(sh.name ORDER BY sh.name) as shrine_names
FROM Spirits as s
LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
LEFT JOIN Shrines as sh ON ss.shrine_id = sh.shrine_id
GROUP BY
  s.spirit_id,
  s.name,
  s.description,
  s.type,
  s.popularity
;

-- Search Shrines (/shrines?name=:shrineNameInput&year=:shrineFoundingYearInput&prefecture=:shrinePrefectureIdInput)
SELECT
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
  , GROUP_CONCAT(sh.name ORDER BY sh.name) as shrine_names
FROM Spirits as s
LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
LEFT JOIN Shrines as sh ON ss.shrine_id = sh.shrine_id
WHERE
  sh.name LIKE :shrineNameInput
  AND sh.founding_year = :shrineFoundingYearInput
  AND sh.prefecture_id = :shrinePrefectureIdInput
GROUP BY
  s.spirit_id,
  s.name,
  s.description,
  s.type,
  s.popularity
;

-- Update a Shrine (/shrines/:shrineIdInput/edit)
UPDATE Shrines
SET
  name = :shrineNameInput
  , founding_year = :shrineFoundingYearInput
  , prefecture_id = :shrinePrefectureIdInput
WHERE shrine_id = :shrineIdInput
;

-- Delete a Shrine (/shrines/:shrineIdInput/delete)
DELETE FROM Shrines
WHERE shrine_id = :shrineIdInput
;

-- -----------------------------------------------------
-- Spirits
-- -----------------------------------------------------
-- Create a Spirit (/spirits/new)
INSERT INTO Spirits (
  name
  , description
  , type
  , popularity
) VALUES (
  :spiritNameInput
  , :spiritDescriptionInput
  , :spiritTypeInput
  , :spiritPopularityInput
)
;
INSERT INTO Spirits_shrines (
  spirit_id
  , shrine_id
) VALUES (
  :spiritId
  , shrineIdInput
)
;

-- Read All Spirits (/spirits)
SELECT
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
  , GROUP_CONCAT(ss.shrine_id ORDER BY ss.shrine_id) as shrine_ids
FROM Spirits as s
LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
GROUP BY
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
;

-- Search Spirits (/spirits/?name=:spiritNameInput&type=:spiritTypeInput)
SELECT
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
  , GROUP_CONCAT(ss.shrine_id ORDER BY ss.shrine_id) as shrine_ids
FROM Spirits as s
LEFT JOIN Spirits_shrines as ss ON s.spirit_id = ss.spirit_id
WHERE
  name = :spiritNameInput
  AND type = :spiritTypeInput
GROUP BY
  s.spirit_id
  , s.name
  , s.description
  , s.type
  , s.popularity
;

-- Update a Spirit (/spirits/:spiritIdInput/edit)
UPDATE Spirits
SET
  name = :spiritNameInput
  , description = :spiritDescriptionInput
  , type = :spiritTypeInput
  , popularity = :spiritPopularityInput
WHERE spirit_id = :spiritIdInput
;
DELETE FROM Spirits_shrines
WHERE spirit_id = :spiritIdInput
;
INSERT INTO Spirits_shrines (spirit_id, shrine_id)
VALUES (:spiritIdInput, :shrineIdInput)
;

-- Delete a Spirit (/spirits/:spiritIdInput/delete)
-- Deleting a Spirit will automatically remove all associated relationships
-- in the Spirits_shrines, Festivals_spirits, and Spirits_myths tables due to ON DELETE CASCADE.
DELETE FROM Spirits
WHERE spirit_id = :spiritIdInput
;

-- -----------------------------------------------------
-- Myths
-- -----------------------------------------------------
-- Create (/myths/new)
INSERT INTO Myths (
  name
  , description
) VALUES (
  , :mythNameInput
  , :mythDescriptionInput
)
;
INSERT INTO Spirits_myths (
  spirit_id
  , myth_id
) VALUES (
  :spiritIdInput
  , :mythId
)
;
-- Read All Myths (/myths)
SELECT
  m.myth_id,
  m.name,
  m.description,
  GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ') AS spirits_names
FROM Myths as m
LEFT JOIN Spirits_myths as sm on m.myth_id = sm.myth_id
LEFT JOIN Spirits as s ON sm.spirit_id = s.spirit_id
GROUP BY
  m.myth_id,
  m.name,
  m.description
;

-- Search Myths (/myths/?name=:mythNameInput)
SELECT
  m.myth_id,
  m.name,
  m.description,
  GROUP_CONCAT(s.name ORDER BY s.name SEPARATOR ', ') AS spirits_names
FROM Myths as m
LEFT JOIN Spirits_myths as sm on m.myth_id = sm.myth_id
LEFT JOIN Spirits as s ON sm.spirit_id = s.spirit_id
WHERE m.name LIKE :mythNameInput
GROUP BY
  m.myth_id,
  m.name,
  m.description
;

-- Update a Myth (/myths/:mythIdInput/edit)
UPDATE Myths
SET
  name = :mythNameInput
  , description = :mythDescriptionInput
  , type = :mythTypeInput
  , popularity = :mythPopularityInput
WHERE myth_id = :mythIdInput
;
DELETE FROM Spirits_shrines
WHERE spirit_id = :mythIdInput
;
INSERT INTO Spirits_shrines (spirit_id, shrine_id)
VALUES (:spiritIdInput, :mythIdInput)
;

-- Delete a Myth (/myths/:mythIdInput/delete)
-- Deleting a Myth will automatically remove all associated relationships
-- in the Spirits_myths and Festivals_myths tables due to ON DELETE CASCADE.
DELETE FROM Myths
WHERE myth_id = :mythIdInput
;

-- -----------------------------------------------------
-- Festivals
-- -----------------------------------------------------
-- Create (/festivals/new)
INSERT INTO Festivals (
  name
  , description
  , start_date
  , end_date
  , shrine_id
) VALUES (
  :festivalNameInput
  , :festivalDescriptionInput
  , :festivalStartDateInput
  , :festivalEndDateInput
  , :festivalShrineIdInput
)
;
INSERT INTO Festivals_myths (
  festival_id
  , myth_id
) VALUES (
  :festivalId
  , :mythIdInput
)
;
INSERT INTO Festivals_spirits (
  festival_id
  , spirit_id
) VALUES (
  :festivalId
  , :spiritIdInput
)
;
-- Read All Festivals (/festivals)
SELECT
  f.festival_id
  , f.name
  , f.description
  , f.start_date
  , f.end_date
  , s.name as shrine_name
  , (SELECT GROUP_CONCAT(m.name ORDER BY m.name)
   FROM Festivals_myths AS fm
   LEFT JOIN Myths as m ON fm.myth_id = m.myth_id
   WHERE fm.festival_id = f.festival_id) AS myth_names
  , (SELECT GROUP_CONCAT(s.name ORDER BY s.name)
   FROM Festivals_spirits AS fs
   LEFT JOIN Spirits as s ON fs.spirit_id = s.spirit_id
   WHERE fs.festival_id = f.festival_id) AS spirit_names
FROM Festivals AS f
LEFT JOIN Shrines as s ON f.shrine_id = s.shrine_id
;

-- Search Festivals (/festivals?name=:festivalNameInput&start_date=:festivalStartDateInput&end_date=:festivalEndDateInput)
SELECT
  f.festival_id
  , f.name
  , f.description
  , f.start_date
  , f.end_date
  , s.name as shrine_name
  , (SELECT GROUP_CONCAT(m.name ORDER BY m.name)
   FROM Festivals_myths AS fm
   LEFT JOIN Myths as m ON fm.myth_id = m.myth_id
   WHERE fm.festival_id = f.festival_id) AS myth_names
  , (SELECT GROUP_CONCAT(s.name ORDER BY s.name)
   FROM Festivals_spirits AS fs
   LEFT JOIN Spirits as s ON fs.spirit_id = s.spirit_id
   WHERE fs.festival_id = f.festival_id) AS spirit_names
FROM Festivals AS f
LEFT JOIN Shrines as s ON f.shrine_id = s.shrine_id
WHERE
  f.name LIKE :festivalNameInput
  AND f.start_date <= :festivalStartDateInput
  AND f.end_date >= :festivalEndDateInput
;

-- Update a Festival (/festivals/:festivalIdInput/edit)
UPDATE Festivals
SET
  name = :fetivalNameInput
  , description = :festivalDescriptionInput
  , start_date = :festivalStartDateInput
  , end_date = :festivalEndDateInput
  , shrine_id = :festivalShrineIdInput
WHERE festival_id = :festivalIdInput
;
DELETE FROM Festivals_myths
WHERE festival_id = :festivalIdInput
;
DELETE FROM Festivals_spirits
WHERE festival_id = :festivalIdInput
;
INSERT INTO Festivals_myths (
  festival_id
  , myth_id
) VALUES (
  :festivalIdInput
  , :mythIdInput
)
;
INSERT INTO Festivals_spirits (
  festival_id
  , spirit_id
) VALUES (
  :festivalIdInput
  , :spiritIdInput
)
;
-- Delete a Festival (/festivals/:festivalIdInput/delete)
-- Deleting a Festival will automatically remove all associated relationships
-- in the Festivals_spirits and Festivals_myths tables due to ON DELETE CASCADE.
DELETE FROM Festivals
WHERE festival_id = :festivalIdInput
;

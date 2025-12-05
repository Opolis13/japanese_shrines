-- Project: Japanese Shrine Database
-- Purpose: To organize and represent relationships between shrines, spirits, myths, and festivals in Japan.
-- Authors: Joshua Wallace and Yasuhiro Kume
-- Group Number: 22
-- This file defines the schema and inserts sample data for the database.

SET FOREIGN_KEY_CHECKS=0;
SET AUTOCOMMIT=0;

-- -----------------------------------------------------
-- Drop tables if they exist
-- -----------------------------------------------------
DROP TABLE IF EXISTS Festivals_spirits;
DROP TABLE IF EXISTS Festivals_myths;
DROP TABLE IF EXISTS Spirits_shrines;
DROP TABLE IF EXISTS Spirits_myths;
DROP TABLE IF EXISTS Festivals;
DROP TABLE IF EXISTS Shrines;
DROP TABLE IF EXISTS Prefectures;
DROP TABLE IF EXISTS Myths;
DROP TABLE IF EXISTS Spirits;

-- -----------------------------------------------------
-- Table `Spirits`
-- This table stores information about spirits,
-- including their name, description, type, and popularity.
-- -----------------------------------------------------
CREATE TABLE Spirits (
  spirit_id INT NOT NULL AUTO_INCREMENT
  , name VARCHAR(100) NOT NULL
  , description VARCHAR(500) NOT NULL
  , type ENUM('KAMI', 'YOKAI', 'NATURE_SPIRIT') NOT NULL
  , popularity INT NOT NULL
  , PRIMARY KEY (spirit_id)
)
;

-- -----------------------------------------------------
-- Table `Myths`
-- This table stores information about myths,
-- including their name, description.
-- -----------------------------------------------------
CREATE TABLE Myths (
  myth_id INT NOT NULL AUTO_INCREMENT
  , name VARCHAR(100) NOT NULL
  , description VARCHAR(500) NOT NULL
  , PRIMARY KEY (myth_id)
)
;


-- -----------------------------------------------------
-- Table `Spirits_myths`
-- -----------------------------------------------------
CREATE TABLE Spirits_myths (
  spirit_id INT NOT NULL
  , myth_id INT NOT NULL
  , PRIMARY KEY (spirit_id, myth_id)
  , FOREIGN KEY (spirit_id) REFERENCES Spirits (spirit_id) ON DELETE CASCADE
  , FOREIGN KEY (myth_id) REFERENCES Myths (myth_id) ON DELETE CASCADE
)
;

-- -----------------------------------------------------
-- Table `Prefectures`
-- This table stores information about Japanese prefectures,
-- including their name.
-- -----------------------------------------------------
CREATE TABLE Prefectures (
  prefecture_id INT NOT NULL AUTO_INCREMENT
  , name VARCHAR(45) NOT NULL
  , PRIMARY KEY (prefecture_id)
)
;

-- -----------------------------------------------------
-- Table `Shrines`
-- This table stores information about shrines,
-- including their location and fouding year.
-- -----------------------------------------------------
CREATE TABLE Shrines (
  shrine_id INT NOT NULL AUTO_INCREMENT
  , name VARCHAR(100) NOT NULL
  , founding_year INT NOT NULL
  , prefecture_id INT
  , PRIMARY KEY (shrine_id)
  , FOREIGN KEY (prefecture_id) REFERENCES Prefectures (prefecture_id) ON DELETE SET NULL
)
;

-- -----------------------------------------------------
-- Table `Spirits_shrines`
-- -----------------------------------------------------
CREATE TABLE Spirits_shrines (
  spirit_id INT NOT NULL
  , shrine_id INT NOT NULL
  , PRIMARY KEY (spirit_id, shrine_id)
  , FOREIGN KEY (spirit_id) REFERENCES Spirits (spirit_id) ON DELETE CASCADE
  , FOREIGN KEY (shrine_id) REFERENCES Shrines (shrine_id) ON DELETE CASCADE
)
;

-- -----------------------------------------------------
-- Table `Festivals`
-- This table stores information about festivals,
-- including their term and the shrine where it will be held.
-- -----------------------------------------------------
CREATE TABLE Festivals (
  festival_id INT NOT NULL AUTO_INCREMENT
  , name VARCHAR(100) NOT NULL
  , description VARCHAR(500) NOT NULL
  , start_date DATE NULL
  , end_date DATE NULL
  , shrine_id INT NOT NULL
  , PRIMARY KEY (festival_id)
  , FOREIGN KEY (shrine_id) REFERENCES Shrines (shrine_id) ON DELETE CASCADE
)
;

-- -----------------------------------------------------
-- Table `Festivals_myths`
-- -----------------------------------------------------
CREATE TABLE Festivals_myths (
  festival_id INT NOT NULL
  , myth_id INT NOT NULL
  , PRIMARY KEY (festival_id, myth_id)
  , FOREIGN KEY (festival_id) REFERENCES Festivals (festival_id) ON DELETE CASCADE
  , FOREIGN KEY (myth_id) REFERENCES Myths (myth_id) ON DELETE CASCADE
)
;

-- -----------------------------------------------------
-- Table `Festivals_spirits`
-- -----------------------------------------------------
CREATE TABLE Festivals_spirits (
  festival_id INT NOT NULL
  , spirit_id INT NOT NULL
  , PRIMARY KEY (festival_id, spirit_id)
  , FOREIGN KEY (festival_id) REFERENCES Festivals (festival_id) ON DELETE CASCADE
  , FOREIGN KEY (spirit_id) REFERENCES Spirits (spirit_id) ON DELETE CASCADE
)
;

-- -----------------------------------------------------
-- Insert data into `Prefectures`
-- -----------------------------------------------------
INSERT INTO Prefectures (
  prefecture_id
  , name
) VALUES
(1, 'Tokyo'),
(2, 'Kyoto'),
(3, 'Tochigi'),
(4, 'Aomori')
;

-- -----------------------------------------------------
-- Insert data into `Shrines`
-- -----------------------------------------------------
INSERT INTO Shrines (
  shrine_id
  , name
  , founding_year
  , prefecture_id
) VALUES
(1, 'Nezu Shrine', 1705, 1),
(2, 'Fushimi Inari-taisha', 711, 2),
(3, 'Chingodo Shrine', 1883, 1),
(4, 'Kabushima Shrine', 1269, 4);

-- -----------------------------------------------------
-- Insert data into `Spirits`
-- -----------------------------------------------------
INSERT INTO Spirits (
  spirit_id
  , name
  , description
  , type
  , popularity
) VALUES
(1, 'Susanoo-no-Mikoto', 'God of the sea, storms, and fields', 'KAMI', 8),
(2, 'Ukanomitama', 'Goddess of food and agriculture', 'KAMI', 12),
(3, 'Inari', 'Japanese kami of foxes, fertility, rice, tea, sake, agriculture', 'KAMI', 1),
(4, 'Tanuki', 'A trickster Yokai, they can shapeshift into other things or people', 'YOKAI', 15),
(5, 'Ichikishima Hime', 'Goddess of the Sea', 'KAMI', 13)
;

-- -----------------------------------------------------
-- Insert data into `Myths`
-- -----------------------------------------------------
INSERT INTO Myths (
  myth_id
  , name
  , description
) VALUES
(1, 'Kojiki', 'An early Japanese chronicle of myths, legends, hymns'),
(2, 'Nihon Shoki', 'The Chronicles of Japan, the second-oldest book of classical Japanese history')
;

-- -----------------------------------------------------
-- Insert data into `Festivals`
-- -----------------------------------------------------
INSERT INTO Festivals (
  festival_id
  , name
  , description
  , start_date
  , end_date
  , shrine_id
) VALUES
(1, 'つつじ祭り Azalea Festival', 'Azalea Festival known for its many pink azalea trees', '2024-03-30', '2024-04-30', 1),
(2, '本宮祭 Motomiya-sai', 'A festival where worshipers from all over the country, who enshrine the spirits of the Inari Okami, visit the parent deity to thank the gods for their daily blessings', '2024-07-20', '2024-07-21', 2),
(3, '蕪島まつり Kaboshima Festival', 'A festival to celebrate black-tailed seagulls', '2024-04-20', '2024-04-21', 4)
;

-- -----------------------------------------------------
-- Insert data into `Spirits_myths`
-- -----------------------------------------------------
INSERT INTO Spirits_myths (
  spirit_id
  , myth_id
) VALUES
(1, 1),
(2, 1),
(3, 2),
(4, 1),
(5, 2)
;

-- -----------------------------------------------------
-- Insert data into `Spirits_shrines`
-- -----------------------------------------------------
INSERT INTO Spirits_shrines (
  spirit_id
  , shrine_id
) VALUES
(1, 1),
(2, 2),
(3, 2),
(4, 3),
(5, 4)
;

-- -----------------------------------------------------
-- Insert data into `Festivals_myths`
-- -----------------------------------------------------
INSERT INTO Festivals_myths (
  festival_id
  , myth_id
) VALUES
(1, 1),
(2, 2),
(3, 2)
;

-- -----------------------------------------------------
-- Insert data into `Festivals_spirits`
-- -----------------------------------------------------
INSERT INTO Festivals_spirits (
  festival_id
  , spirit_id
) VALUES
(1, 1),
(2, 3),
(3, 4)
;

SET FOREIGN_KEY_CHECKS=1;
COMMIT;

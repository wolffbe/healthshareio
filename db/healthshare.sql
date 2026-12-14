-- Healthshare.io database: tables as in the 2020 prototype, with example
-- data around Hamburg. All institutions, contacts and phone numbers are
-- made up. Loaded by docker compose on the first start.

SET NAMES utf8mb4;

CREATE TABLE tbl_institutions (
  institutionid int NOT NULL AUTO_INCREMENT,
  name varchar(300) NOT NULL,
  type varchar(100) NOT NULL,          -- 'medical' or 'company'
  address varchar(300) NOT NULL,
  contact varchar(200) NOT NULL,
  telephone varchar(45) NOT NULL,
  lat float DEFAULT NULL,
  lng float DEFAULT NULL,
  PRIMARY KEY (institutionid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- what medical institutions need
CREATE TABLE tbl_demand (
  demandid int NOT NULL AUTO_INCREMENT,
  fk_institutionid int NOT NULL,
  objecttype varchar(200) NOT NULL,    -- 'disinfectant', 'gloves' or 'masks'
  amount int NOT NULL,
  PRIMARY KEY (demandid),
  CONSTRAINT fk_institutionid FOREIGN KEY (fk_institutionid) REFERENCES tbl_institutions (institutionid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- what companies offer or have given
CREATE TABLE tbl_supply (
  supplyid int NOT NULL AUTO_INCREMENT,
  fk_institutionid int NOT NULL,
  objecttype varchar(200) NOT NULL,
  amount int NOT NULL,
  PRIMARY KEY (supplyid),
  CONSTRAINT fk_insitutionid FOREIGN KEY (fk_institutionid) REFERENCES tbl_institutions (institutionid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- a donation: one supply row given to meet a demand
CREATE TABLE tbl_deliveries (
  deliveryid int NOT NULL AUTO_INCREMENT,
  fk_supplyid int NOT NULL,
  fk_demandid int NOT NULL,
  fk_supplier int NOT NULL,
  fk_demander int NOT NULL,
  PRIMARY KEY (deliveryid),
  CONSTRAINT fk_supplyid FOREIGN KEY (fk_supplyid) REFERENCES tbl_supply (supplyid),
  CONSTRAINT fk_demandid FOREIGN KEY (fk_demandid) REFERENCES tbl_demand (demandid),
  CONSTRAINT fk_supplierid FOREIGN KEY (fk_supplier) REFERENCES tbl_institutions (institutionid),
  CONSTRAINT fk_demanderid FOREIGN KEY (fk_demander) REFERENCES tbl_institutions (institutionid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO tbl_institutions VALUES
(1,'Krankenhaus am Lohmühlenpark','medical','Lohmühlenstraße 5, 20099 Hamburg','Dr. Anna Beispiel','040 1234501',53.5526,10.0186),
(2,'Facharztpraxis für Pneumologie St. Georg','medical','Steindamm 32, 20099 Hamburg','Dr. Jan Muster','040 1234502',53.5537,10.0128),
(3,'Gesundheitszentrum Altstadt','medical','Kurze Mühren 6, 20095 Hamburg','Max Mustermann','040 1234503',53.553,10.0036),
(4,'Hausarztpraxis Hammerbrook','medical','Grootsruhe 2, 20537 Hamburg','Dr. Paula Schulz','040 1234504',53.5551,10.0425),
(5,'Gemeinschaftspraxis am Hein-Köllisch-Platz','medical','Hein-Köllisch-Platz 1, 20359 Hamburg','Dr. Erika Musterfrau','040 1234505',53.5477,9.95751),
(6,'Gemeinschaftspraxis St. Pauli','medical','Clemens-Schultz-Straße 90, 20359 Hamburg','Tom Beispiel','040 1234506',53.5524,9.96396),
(7,'Hebammenpraxis Eimsbüttel','medical','Armbruststraße 9, 20257 Hamburg','Lena Muster','040 1234507',53.575,9.94274),
(8,'Rettungswache Hamburg Nord','medical','Alfredstraße 9, 22087 Hamburg','Kai Probe','040 1234508',53.5931,10.0077),
(9,'Seniorenhaus an der Alster','medical','Maria-Louisen-Straße 30, 22301 Hamburg','Ida Exempel','040 1234509',53.5597,10.0088),
(10,'Beispiel Logistik GmbH','company','Holzdamm 28, 20099 Hamburg','Satoshi Nakamoto','040 1234510',53.5559,10.0056),
(11,'Sprachschule am Hühnerposten','company','Hühnerposten 1, 20097 Hamburg','Clara Lehrer','040 1234511',53.549,10.0084),
(12,'Friseursalon Schnittig','company','Greifswalder Straße 40, 20099 Hamburg','Ben Schere','040 1234512',53.5559,10.0118),
(13,'Tattoo-Studio Nadelstich','company','Rosenstraße 2, 20095 Hamburg','Mia Tinte','040 1234513',53.5533,10.0014),
(14,'Lackiererei Nord','company','Hofweg 12, 22085 Hamburg','Paul Pinsel','040 1234514',53.567,10.0077),
(15,'Restaurant Alsterblick','company','Lange Reihe 50, 20099 Hamburg','Sophie Koch','040 1234515',53.5589,10.0056);

INSERT INTO tbl_demand VALUES
(1,1,'disinfectant',100),(2,1,'gloves',100),(3,1,'masks',260),
(4,3,'masks',800),(5,4,'masks',3070),(6,2,'masks',80),(7,5,'masks',120),
(8,2,'disinfectant',30),(9,4,'disinfectant',70),(10,6,'masks',500),
(11,7,'gloves',200),(12,7,'masks',150),(13,8,'disinfectant',40),(14,8,'masks',300),
(15,9,'gloves',400),(16,9,'masks',250),(17,9,'disinfectant',60);

-- open offers (1-7) and given donations (8-14)
INSERT INTO tbl_supply VALUES
(1,14,'masks',500),(2,11,'masks',50),(3,11,'disinfectant',500),(4,15,'disinfectant',600),
(5,12,'disinfectant',750),(6,15,'masks',100),(7,12,'masks',50),
(8,10,'masks',750),(9,10,'gloves',200),(10,10,'disinfectant',50),
(11,13,'disinfectant',60),(12,12,'masks',100),(13,12,'gloves',50),(14,12,'disinfectant',20);

INSERT INTO tbl_deliveries VALUES
(1,8,5,10,4),(2,9,15,10,9),(3,10,17,10,9),
(4,11,9,13,4),(5,12,4,12,3),(6,13,2,12,1),(7,14,1,12,1);

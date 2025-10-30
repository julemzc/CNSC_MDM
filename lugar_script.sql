/*** RDM LUGAR***/

-- tipo_lugar
DROP TABLE rdm.lugar_tipo;
CREATE TABLE rdm.lugar_tipo (
	id int4 NOT NULL,
	nombre varchar(64) NULL,
	CONSTRAINT lugar_tipo_pk PRIMARY KEY (id)
);
INSERT INTO rdm.lugar_tipo (id,nombre) VALUES
	 (1,'País'),
	 (2,'Departamento'),
	 (3,'Municipio'),
	 (4,'Área rural');


-- area_rural_tipo
DROP TABLE rdm.area_rural_tipo;
CREATE TABLE rdm.area_rural_tipo (
	id int4 NOT NULL,
	nombre varchar(64) NULL,
	CONSTRAINT area_rural_tipo_pk PRIMARY KEY (id)
);
INSERT INTO rdm.area_rural_tipo (id,nombre) VALUES
	 (1,'Corregimiento'),
	 (2,'Barrio'),
	 (3,'Caserío'),
	 (4,'Centro Poblado'),
	 (5,'Vereda'),
	 (6,'Inspección de Policía'),
	 (7,'Área no municipalizada');

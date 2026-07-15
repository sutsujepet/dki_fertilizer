/*
    id              Numerisch       Identifier of point, primary key
    Temperature     Numerisch       Temperatur
    Humidity        Numerisch       Relative Luftfeuchtigkeit
    Potassium       Numerisch       Kaliumgehalt im Boden
    Moisture        Numerisch       Bodenfeuchtigkeit
    Soil Type       Kategorisch     Bodentyp
    Crop Type       Kategorisch     Kulturpflanzenart
    Nitrogen        Numerisch       Stickstoffgehalt im Boden
    Phosphorous     Numerisch       Phosporgehalt im Boden
    Fertilizer Name Kategorisch     Düngemittelname
 */

---------------------------------
-- 1:1 abbildung der csv daten
---------------------------------

create table test_raw (
    id                  bigint      not null,
    Temperature         smallint    not null,
    Humidity            smallint    not null,
    Moisture            smallint    not null,
    Soil_Type           varchar(32) not null,
    Crop_Type           varchar(32) not null,
    Nitrogen            smallint    not null,
    Potassium           smallint    not null,
    Phosphorous         smallint    not null
);

create table train_raw (
    like test_raw including all,
    Fertilizer_Name     varchar(32) not null
);

----------------
-- Encodierung
----------------

--create type soil as enum('Clayey', 'Loamy', 'Red', 'Sandy');
--create type crop as enum('Sugarcane', ...)
--    :
--    :
-- -> aufwändig -> Bestimmen aller Kategorien

create temporary table categories_template (-- wird verwendet als dynamisches enum -> laufende aktualisierung bei befüllen der datenbank
    id serial           primary key,
    name varchar(32)    unique not null
);

create table soil_categories (like categories_template including all);
create table crop_categories (like categories_template including all);
create table fertilizer_categories (like categories_template including all);

/*
create table encoded (
    id                  bigint      not null,
    Temperature         smallint    not null,
    Humidity            smallint    not null,
    Potassium           smallint    not null,
    Moisture            smallint    not null,
    --Clayey
    --Loamy
    --Red
    --Sandy

    Nitrogen            smallint    not null,
    Phosphorous         smallint    not null,
    Fertilizer_Name     varchar(32) not null
);
*/

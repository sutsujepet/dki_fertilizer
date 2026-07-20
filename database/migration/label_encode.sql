-- leeren von tabelle
-- Labelencoding von soil_type, crop_type und fertilizer name in den rohdaten
-- speichern in tabelle train_label_encoded

truncate table train_label_encoded RESTART IDENTITY CASCADE;
insert into train_label_encoded
select r.id as id,
       Temperature,
       Humidity,
       Moisture,
       s.id as Soil_Type,
       c.id as Crop_Type,
       Nitrogen,
       Potassium,
       Phosphorous,
       f.id as Fertilizer_Name
from train_raw r
    join crop_categories c on c.name = r.crop_type
    join soil_categories s on s.name = r.soil_type
    join fertilizer_categories f on f.name = r.fertilizer_name;

-- Bsp.: - encoding von crop_type nach id von crop_categories
/*
select c.id as crop_type
from train_raw r
    join crop_categories c on c.name = r.crop_type
*/
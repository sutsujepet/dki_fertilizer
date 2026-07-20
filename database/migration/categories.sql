-- leert die xxxx_categories tabellen,
-- identifiziert alle Kategorieelemente von crop, soil und fertilizer
-- und befüllt xxxx_categories tabellen mit diesen Elementen

truncate table crop_categories RESTART IDENTITY CASCADE;
insert into crop_categories (name)
    select distinct crop_type
    from train_raw
    order by crop_type;

truncate table soil_categories RESTART IDENTITY CASCADE;
insert into soil_categories (name)
    select distinct soil_type
    from train_raw
    order by soil_type;

truncate table fertilizer_categories RESTART IDENTITY CASCADE;
insert into fertilizer_categories (name)
    select distinct fertilizer_name
    from train_raw
    order by fertilizer_name;
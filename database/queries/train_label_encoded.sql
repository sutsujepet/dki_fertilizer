select * from train_label_encoded

select
    array_position(enum_range(NULL::soil), soil)::smallint AS soil_type_encoded
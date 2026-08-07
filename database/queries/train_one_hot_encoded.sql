-- postgreSQL kennt kein natives transponieren bzw. pivoting.
-- Die spalten namen müssen vor der ausführung bekannt sein.
-- somit folgt die unten aufgeführte einzig mögliche lösung für one hot encoding
-- der kategorischen spalten soil_type und crop_type.
-- Da fertilizer_name die Zielklasse ist, muss hier Label encoding verwendet werden (Durch Scikit-learn verlangt)
-- Alternativ könnte die aufgeführte lösung dynamisch generiert werden:
--      - dies wäre z.b. mit einer bibliothek wie dbt_ml_preprocessing
--        (https://hub.getdbt.com/omnata-labs/dbt_ml_preprocessing/latest/)
--      - oder anderweitigem bauen dieser sql-query möglich
-- bei dieser lösung müssen neue soil oder crop typen manuell eingepflegt werden.

select id,
       temperature,
       humidity,
       moisture,
       -- soil_type one hot encoded
       soil_type = '0' as soil_0,
       soil_type = '1' as soil_1,
       soil_type = '2' as soil_2,
       soil_type = '3' as soil_3,
       soil_type = '4' as soil_4,
       -- crop_type one hot encoded
       crop_type = '0' as crop_0,
       crop_type = '1' as crop_1,
       crop_type = '2' as crop_2,
       crop_type = '3' as crop_3,
       crop_type = '4' as crop_4,
       crop_type = '5' as crop_5,
       crop_type = '6' as crop_6,
       crop_type = '7' as crop_7,
       crop_type = '8' as crop_8,
       crop_type = '9' as crop_9,
       crop_type = '10'as crop_10,
       Nitrogen,
       Potassium,
       Phosphorous,
       -- fertilizer_name label encoded
       fertilizer_name
from train_label_encoded;
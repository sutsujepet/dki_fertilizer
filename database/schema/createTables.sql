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

-- Frage: - brauchen wir die test daten von Kaggle? die sind doch eh nicht mit fertilizer gelabelt
--        - oder existieren die irgendwo geläbelt?
--        - sonst eigener test/train split nur auf die trainingsdaten von Kaggle

create table test_raw (
    id                  bigint      primary key,
    Temperature         smallint    not null,
    Humidity            smallint    not null,
    Moisture            smallint    not null,
    Soil_Type           varchar(32) not null,
    Crop_Type           varchar(32) not null,
    Nitrogen            smallint    not null,
    Potassium           smallint    not null,
    Phosphorous         smallint    not null
);

create table train_raw (    -- trainingsdaten wie testdaten + Fertilizer_Name
    like test_raw including all,
    Fertilizer_Name     varchar(32) not null
);

----------------
-- Encodierung
----------------

/* -- Ansatz mit enumeration:

create type soil as enum ( -- Keine direkt feststellbare reihenfolge -> braucht One-Hot Encoding
                           -- Vielleicht sind Clayey und Loamy näher zusammen als der rest aber ka
    'Clayey', 'Loamy', 'Red', 'Sandy', 'Black'
);

create type crop as enum ( -- Alles stark unterschiedliche Plazen -> One-Hot Encoding
                           -- Vielleicht sind Wheat Cotton und Maize näher zusammen als der rest aber ka
    'Sugarcane', 'Barley', 'Cotton', 'Ground Nuts',
    'Maize', 'Millets', 'Oil seeds', 'Paddy',
    'Pulses', 'Tobacco', 'Wheat'
);

create type fertilizer as enum ( -- Ich hab keine Ahnung wie nah diese zusammen sind
    '10-26-26', '14-35-14', '17-17-17',
    '20-20', '28-28', 'DAP', 'Urea'
);

--> reines Label encoding ist nicht sinnvoll, da dies dem Modell eine Reihenfolge der Kategorien suggerieren würde.
--      Genauer:    Für baumbasierte Modelle (XGBoost, LightGBM, Random Forest) ist das meist unproblematisch,
--                  da Splits beliebige Schwellenwerte nutzen können und die "falsche" Ordnung einfach mehr Splits kostet,
--                  aber nicht grundsätzlich falsche Ergebnisse liefert.
--                  Bei linearen Modellen oder KNN wäre eine ungerechtfertigte Ordinalität dagegen ein echtes Problem.
--> One-Hot Encoding wäre die einfachste alternative. Nachteil: Mehr spalten
--> Alternativ: Kombination von One-Hot und label
--> Möglicherweise Overkill: encodieren durch Wissen über den Kategorieraum (z.b. Bei Farben der Farbraum)
--  (mit z.b. distanzmaßen oder trigonometrischer transformation). Nachteil: Kategorieraum muss bekannt sein

create table test_label_encoded ( -- enums haben reihenfolge -> dies wäre Label encoding und kein One-Hot Encoding
    id              bigint primary key,
    Temperature     smallint not null,
    Humidity        smallint not null,
    Moisture        smallint not null,
    Soil_Type       soil not null,
    Crop_Type       crop not null,
    Nitrogen        smallint not null,
    Potassium       smallint not null,
    Phosphorous     smallint not null
);

create table train_label_encoded ( -- trainingsdaten wie testdaten + Fertilizer_Name
    like test_label_encoded including all,
    Fertilizer_Name     fertilizer not null
);*/

-- Frage: Wo One Hot encoden?
-- etvt. wäre es auch möglich Labelencoded zu speichern und dynamisch auf daten Abruf zu one hot encoden

----------------------------------------------------------------------

-- Problem: - Enums können nicht direkt in integer gecasted werden.
--          - abfrage von phyton aus resultiert in strings
--          - ermittlung der Kategorieelemente erfolgt in excel

-- Lösung:  - Ermittlung der Kategorieelemente in sql (siehe schema/createCategories.sql und migration/categories.sql)
--          - speichern mit Labelencodierung in train_label encoded (siehe unten und migration/label_encode.sql)
--              -> label encodierung ist einfach (keine zusätzlichen spalten) und relativ informationsdicht (im vgl. zu speicherung als vchar)
--              -> die rohdaten müssten nach migration gedropt werden um speicher freizugeben
--              -> die labelencodierten daten bieten so mit den Kategorietabellen die relativ zum training statische informationsquelle
--          - Andere encodierungen können dynamisch auf abfrage vorgenommen werden, da der datensatz nicht allzu groß ist

create table train_label_encoded ( -- trainingsdaten wie testdaten + Fertilizer_Name
    id              bigint primary key,
    Temperature     smallint not null,
    Humidity        smallint not null,
    Moisture        smallint not null,
    Soil_Type       smallint not null,
    Crop_Type       smallint not null,
    Nitrogen        smallint not null,
    Potassium       smallint not null,
    Phosphorous     smallint not null,
    Fertilizer_Name smallint not null
);



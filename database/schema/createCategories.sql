-- erstellt xxxx_categories Tabellen zur haltung aller einzigartigen Kategorieelemente

create table soil_categories (
    id serial           primary key,
    name varchar(32)    unique not null
);

create table crop_categories (
    id serial           primary key,
    name varchar(32)    unique not null
);

create table fertilizer_categories (
    id serial           primary key,
    name varchar(32)    unique not null
);
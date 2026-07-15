copy test_raw
    from  'database/kaggleData/test.csv'
    delimiter ',' csv header;

copy train_raw
    from  'database/kaggleData/train.csv'
    delimiter ',' csv header;
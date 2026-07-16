-- Datagrip bietet die Ausführung von psql meta commands nicht an.
-- Siehe Issue DBE-4660: https://youtrack.jetbrains.com/issue/DBE-4660
-- sonst würden die folgenden der metacommands verwendet werden:

/*
\copy test_raw
    from  'database/kaggleData/test.csv'
    delimiter ',' csv header;

\copy train_raw
    from  'database/kaggleData/train.csv'
    delimiter ',' csv header;
*/

-- Dies könnte durch das Erstellen einer exteren Werkzeug Konfiguration ermöglicht werden:
--    https://www.jetbrains.com/help/datagrip/using-database-cli-tools.html

-- Alternativ können die csv dateien über das kontext menu von datagrip importiert werden:
-- Database Explorer -> Rechtsklick auf jeweilige Tabelle -> Import/Export
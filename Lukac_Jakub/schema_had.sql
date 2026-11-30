DROP TABLE IF EXISTS hra;
DROP TABLE IF EXISTS hrac;


CREATE TABLE hrac (
    id     INTEGER PRIMARY KEY,          
    jmeno  VARCHAR(50) NOT NULL UNIQUE   
);


CREATE TABLE hra (
    id       INTEGER PRIMARY KEY,                 
    hrac_id  INTEGER NOT NULL,                    
    skore    INTEGER NOT NULL DEFAULT 0,          
    datum    DATETIME DEFAULT CURRENT_TIMESTAMP,  
    FOREIGN KEY (hrac_id) REFERENCES hrac(id)     
);


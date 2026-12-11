"""Initialize only the named, POC-specific objects; never reset existing data."""
import os
import oracledb

DSN = os.environ.get('ORACLE_DSN', '127.0.0.1:1521/XEPDB1')
def connect(user):
    return oracledb.connect(user=user, password=os.environ[user + '_PASSWORD'], dsn=DSN)

def exists(cur, sql, name):
    cur.execute(sql, name=name)
    return cur.fetchone()[0] > 0

with connect('DBA_ADMIN') as db:
    c = db.cursor()
    for sql in ('GRANT CREATE TABLE, CREATE SEQUENCE, CREATE TRIGGER TO APP_RUNTIME',
                'ALTER USER APP_RUNTIME QUOTA UNLIMITED ON USERS',
                'GRANT CREATE TABLE, CREATE VIEW TO PII_ADMIN',
                'ALTER USER PII_ADMIN QUOTA UNLIMITED ON USERS'):
        c.execute(sql)
    if not exists(c, 'SELECT COUNT(*) FROM DBA_ROLES WHERE ROLE = :name', 'POC_MASKED_READER'):
        c.execute('CREATE ROLE POC_MASKED_READER')

with connect('PII_ADMIN') as db:
    c = db.cursor()
    if not exists(c, 'SELECT COUNT(*) FROM USER_TABLES WHERE TABLE_NAME = :name', 'POC_EMPLOYEE'):
        c.execute('''CREATE TABLE POC_EMPLOYEE (id NUMBER PRIMARY KEY, employee_number VARCHAR2(24) NOT NULL UNIQUE,
            first_name VARCHAR2(80) NOT NULL, last_name VARCHAR2(80) NOT NULL,
            email VARCHAR2(254) NOT NULL, phone VARCHAR2(24) NOT NULL, organizational_unit VARCHAR2(80) NOT NULL)''')
    for row in [(1,'SYN-1001','Synthetic','Employee','synthetic.employee@example.test','555-0101','synthetic-unit-a'),
                (2,'SYN-1002','Sample','Colleague','sample.colleague@example.test','555-0102','synthetic-unit-a'),
                (3,'SYN-2001','Other','Unit','other.unit@example.test','555-0201','synthetic-unit-b')]:
        c.execute('''MERGE INTO POC_EMPLOYEE t USING (SELECT :id id FROM dual) s ON (t.id=s.id)
            WHEN NOT MATCHED THEN INSERT (id,employee_number,first_name,last_name,email,phone,organizational_unit)
            VALUES (:id,:employee_number,:first_name,:last_name,:email,:phone,:unit)''', dict(zip(('id','employee_number','first_name','last_name','email','phone','unit'), row)))
    db.commit()
    c.execute('''CREATE OR REPLACE VIEW POC_EMPLOYEE_MASKED AS SELECT id, organizational_unit,
        'Synthetic' first_name, 'Record ' || TO_CHAR(id) last_name, '***' || SUBSTR(employee_number,-4) employee_number,
        SUBSTR(email,1,1) || '***@' || SUBSTR(email, INSTR(email,'@')+1) email,
        '***-**' || SUBSTR(phone,-2) phone FROM POC_EMPLOYEE''')
    c.execute('GRANT SELECT ON POC_EMPLOYEE_MASKED TO POC_MASKED_READER')

with connect('DBA_ADMIN') as db:
    c = db.cursor()
    for account in ('APP_RUNTIME','DEV_READONLY','PROD_SUPPORT_READONLY'):
        c.execute('GRANT POC_MASKED_READER TO ' + account)
    print('Oracle POC schema and masked-reader grants provisioned.')

import os, oracledb
with oracledb.connect(user='APP_RUNTIME', password=os.environ['APP_RUNTIME_PASSWORD'], dsn=os.environ.get('ORACLE_DSN','127.0.0.1:1521/XEPDB1')) as db:
    db.cursor().execute('GRANT SELECT ON EMPLOYEES_AUDITEVENT TO AUDIT_READONLY')
print('Audit reader grant configured.')

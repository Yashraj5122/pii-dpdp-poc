"""Integration checks using real account sessions; output never includes row values."""
import os
import oracledb
DSN = os.environ.get('ORACLE_DSN', '127.0.0.1:1521/XEPDB1')
def connect(name):
    return oracledb.connect(user=name, password=os.environ[name + '_PASSWORD'], dsn=DSN)
def allowed(cur, sql):
    try:
        cur.execute(sql)
        cur.fetchall()
        return True
    except oracledb.DatabaseError as exc:
        error, = exc.args
        if error.code in (942, 1031, 904):
            return False
        raise
for name in ('APP_RUNTIME','DEV_READONLY','PROD_SUPPORT_READONLY','AUDIT_READONLY','PII_ADMIN','DBA_ADMIN'):
    with connect(name) as db:
        c = db.cursor()
        raw = allowed(c, 'SELECT email FROM PII_ADMIN.POC_EMPLOYEE')
        masked = allowed(c, 'SELECT id, email FROM PII_ADMIN.POC_EMPLOYEE_MASKED')
        audit = allowed(c, 'SELECT id FROM APP_RUNTIME.EMPLOYEES_AUDITEVENT')
        raw_predicate = allowed(c, "SELECT id FROM PII_ADMIN.POC_EMPLOYEE_MASKED WHERE phone = '555-0101'")
        hidden_column = allowed(c, 'SELECT employee_number_raw FROM PII_ADMIN.POC_EMPLOYEE_MASKED')
        assert raw == (name in ('PII_ADMIN','DBA_ADMIN')), name + ' raw privilege mismatch'
        assert masked == (name in ('APP_RUNTIME','DEV_READONLY','PROD_SUPPORT_READONLY','PII_ADMIN','DBA_ADMIN')), name + ' view privilege mismatch'
        assert audit == (name in ('APP_RUNTIME','AUDIT_READONLY','DBA_ADMIN')), name + ' audit privilege mismatch'
        assert not hidden_column, name + ' unexpected hidden column'
        if masked:
            c.execute("SELECT count(*) FROM PII_ADMIN.POC_EMPLOYEE_MASKED WHERE phone = '555-0101'")
            assert c.fetchone()[0] == 0, name + ' raw predicate matched'
        print(name + ': permission checks passed')

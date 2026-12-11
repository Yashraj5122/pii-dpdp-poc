"""Oracle reads: the ordinary connection only sees the masked view."""
import os
import oracledb
from django.db import connection

COLUMNS = 'id, employee_number, first_name, last_name, email, phone, organizational_unit'

def _query(sql, params):
    with connection.cursor() as cursor:
        cursor.execute(sql, params)
        keys = [column[0].lower() for column in cursor.description]
        return [dict(zip(keys, row)) for row in cursor.fetchall()]

def list_employees(unit):
    return _query(f'SELECT {COLUMNS} FROM PII_ADMIN.POC_EMPLOYEE_MASKED WHERE organizational_unit = :unit ORDER BY id', {'unit': unit})

def get_employee(employee_id):
    rows = _query(f'SELECT {COLUMNS} FROM PII_ADMIN.POC_EMPLOYEE_MASKED WHERE id = :employee_id', {'employee_id': employee_id})
    return rows[0] if rows else None

def reveal(employee_id):
    with oracledb.connect(user='PII_ADMIN', password=os.environ['PII_ADMIN_PASSWORD'],
                          dsn=os.environ.get('ORACLE_DSN', '127.0.0.1:1521/XEPDB1')) as db:
        with db.cursor() as cursor:
            cursor.execute('SELECT email, phone FROM POC_EMPLOYEE WHERE id = :employee_id', employee_id=employee_id)
            row = cursor.fetchone()
            if row is None:
                raise LookupError('Employee unavailable')
            return {'email': row[0], 'phone': row[1]}

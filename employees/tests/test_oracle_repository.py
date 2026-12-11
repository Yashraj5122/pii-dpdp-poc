from unittest import TestCase
from unittest.mock import patch


class OracleRepositoryTests(TestCase):
    def test_list_filters_unit_in_database_and_exposes_only_masked_columns(self):
        from employees import oracle_repository
        with patch.object(oracle_repository, '_query', return_value=[]) as query:
            oracle_repository.list_employees('synthetic-unit-a')
        sql, params = query.call_args.args
        self.assertIn('PII_ADMIN.POC_EMPLOYEE_MASKED', sql)
        self.assertIn('organizational_unit = :unit', sql.lower())
        self.assertEqual(params, {'unit': 'synthetic-unit-a'})
        self.assertNotIn('email_raw', sql.lower())

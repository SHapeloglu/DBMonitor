"""FR-SEC-01 şema kapsamı: config'te sensitive_schemas varsa sorgu yalnızca bu şemalara daraltılır, yoksa eski davranış korunur."""

from unittest.mock import MagicMock

from adapters.mysql_adapter import MySQLAdapter, HASSAS_KOLONLAR
from adapters.postgresql_adapter import PostgreSQLAdapter


def _mysql(extra: dict) -> MySQLAdapter:
    cfg = {"name": "t", "host": "h", "port": 3306, "db_name": "d", "db_type": "mysql", **extra}
    adapter = MySQLAdapter(cfg)
    adapter._fetchall = MagicMock(return_value=[])
    return adapter


def test_mysql_without_sensitive_schemas_keeps_default_scope():
    adapter = _mysql({})
    adapter._check_sensitive_columns()
    sql, params = adapter._fetchall.call_args[0]
    assert "TABLE_SCHEMA IN" not in sql
    assert params == tuple(HASSAS_KOLONLAR)


def test_mysql_sensitive_schemas_adds_parameterized_filter():
    adapter = _mysql({"sensitive_schemas": ["dwh", "dwh_stage"]})
    adapter._check_sensitive_columns()
    sql, params = adapter._fetchall.call_args[0]
    assert "AND TABLE_SCHEMA IN (%s,%s)" in sql
    assert params == ("dwh", "dwh_stage") + tuple(HASSAS_KOLONLAR)


def test_mysql_empty_sensitive_schemas_is_treated_as_unset():
    adapter = _mysql({"sensitive_schemas": []})
    adapter._check_sensitive_columns()
    sql, params = adapter._fetchall.call_args[0]
    assert "TABLE_SCHEMA IN" not in sql
    assert params == tuple(HASSAS_KOLONLAR)


def test_postgresql_sensitive_schemas_passes_schema_array():
    adapter = PostgreSQLAdapter({"name": "t", "host": "h", "port": 5432, "db_name": "d",
                                 "db_type": "postgresql", "sensitive_schemas": ["dwh"]})
    cur = MagicMock()
    cur.fetchall.return_value = []
    adapter._conn = MagicMock()
    adapter._conn.cursor.return_value.__enter__.return_value = cur
    adapter._check_sensitive_columns()
    sql, params = cur.execute.call_args[0]
    assert "table_schema = ANY(%s)" in sql
    assert params[0] == ["dwh"]


def test_smtp_pass_is_in_sensitive_list():
    assert "smtp_pass" in HASSAS_KOLONLAR
    assert "smtp_password" in HASSAS_KOLONLAR


def test_mysql_sensitive_check_false_skips_query():
    adapter = _mysql({"sensitive_check": False})
    assert adapter._check_sensitive_columns() == []
    adapter._fetchall.assert_not_called()


def test_postgresql_sensitive_check_false_skips_query():
    adapter = PostgreSQLAdapter({"name": "t", "host": "h", "port": 5432, "db_name": "d",
                                 "db_type": "postgresql", "sensitive_check": False})
    adapter._conn = MagicMock()
    assert adapter._check_sensitive_columns() == []
    adapter._conn.cursor.assert_not_called()


def test_mysql_sensitive_exclude_adds_parameterized_not_in():
    adapter = _mysql({"sensitive_exclude": ["DQ.users.password"]})
    adapter._check_sensitive_columns()
    sql, params = adapter._fetchall.call_args[0]
    assert "NOT IN (%s)" in sql
    assert params == tuple(HASSAS_KOLONLAR) + ("dq.users.password",)


def test_mysql_empty_sensitive_exclude_is_unset():
    adapter = _mysql({"sensitive_exclude": []})
    adapter._check_sensitive_columns()
    sql, params = adapter._fetchall.call_args[0]
    assert "CONCAT(TABLE_SCHEMA, '.', TABLE_NAME, '.', COLUMN_NAME)" not in sql
    assert params == tuple(HASSAS_KOLONLAR)


def test_postgresql_sensitive_exclude_passes_array():
    adapter = PostgreSQLAdapter({"name": "t", "host": "h", "port": 5432, "db_name": "d",
                                 "db_type": "postgresql", "sensitive_exclude": ["dq.users.password"]})
    cur = MagicMock()
    cur.fetchall.return_value = []
    adapter._conn = MagicMock()
    adapter._conn.cursor.return_value.__enter__.return_value = cur
    adapter._check_sensitive_columns()
    sql, params = cur.execute.call_args[0]
    assert "<> ALL(%s)" in sql
    assert params[-1] == ["dq.users.password"]

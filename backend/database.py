"""Picks the storage chosen by DB_ENGINE. SQLite is the default."""
import config

if config.DB_ENGINE == "mysql":
    from database_mysql import *  # noqa: F401,F403
elif config.DB_ENGINE == "sqlite":
    from database_sqlite import *  # noqa: F401,F403
else:
    raise RuntimeError(f"DB_ENGINE must be 'sqlite' or 'mysql', not '{config.DB_ENGINE}'")

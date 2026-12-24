"""
Alembic migration environment.

File ini di-modifikasi dari template `alembic init` default untuk:
1. Load DB URL dari app.config (yang baca .env), bukan dari alembic.ini.
2. Pakai Base.metadata dari app.db.base sebagai target.
3. Import semua ORM models supaya autogenerate aware tentang tabel.
"""

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# ----- Path setup -----
# Tambah project root ke sys.path supaya bisa import dari `app.*`
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# ----- Project imports (HARUS setelah sys.path setup) -----
from app.config import settings  # noqa: E402
from app.db.base import Base  # noqa: E402

# Import semua models supaya Base.metadata aware tentang semua tabel.
# Saat Minggu 2 dokter buat model baru, import-nya HARUS muncul di sini juga
# (atau di app/db/models/__init__.py).
from app.db.models import *  # noqa: F401, F403, E402

# ----- Alembic Config object -----
config = context.config

# Set sqlalchemy.url dinamis dari settings (override yang di alembic.ini).
# S3: pakai migrate_database_url (fallback ke database_url bila DB_MIGRATE_USER kosong).
config.set_main_option("sqlalchemy.url", settings.migrate_database_url)

# Interpret config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata untuk autogenerate
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

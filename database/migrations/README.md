# PLANTIQ database migrations

Place future one-time, additive SQL changes in this folder using ordered names, for example:

- `001_add_sensor_lookup_index.sql`
- `002_add_crop_notes_column.sql`

Run them with `python database/migrate.py`.

The runner records applied filenames in `plantiq_schema_migrations` and skips them on later runs. Never edit a migration after it has been applied; create a new numbered file instead. Back up production data before structural changes.

The baseline `database/schema.sql` is checked on every run with DROP statements stripped and CREATE TABLE made idempotent. It creates missing tables; it does not alter columns in existing tables. Use a new numbered migration for changes to existing tables.

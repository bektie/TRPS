from alembic import op
revision='0002'
down_revision='0001'
def upgrade():
    for sql in 'CREATE INDEX events_time ON access_events(created_at DESC); CREATE INDEX events_code_time ON access_events(code,created_at DESC);'.split(';'):
        if sql.strip(): op.execute(sql)
def downgrade():
    for sql in 'DROP INDEX events_code_time; DROP INDEX events_time;'.split(';'):
        if sql.strip(): op.execute(sql)

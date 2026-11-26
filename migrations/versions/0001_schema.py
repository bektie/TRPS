from alembic import op
revision='0001'
down_revision=None
def upgrade():
    for sql in "CREATE TABLE credentials(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),code text NOT NULL UNIQUE,name text NOT NULL,blocked boolean NOT NULL DEFAULT false,valid_from timestamptz NOT NULL,valid_until timestamptz NOT NULL,created_at timestamptz NOT NULL DEFAULT now(),CHECK(valid_until>valid_from));\nCREATE TABLE presence(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),code text NOT NULL UNIQUE REFERENCES credentials(code),inside boolean NOT NULL,created_at timestamptz NOT NULL DEFAULT now());\nCREATE TABLE access_events(id uuid PRIMARY KEY,code text NOT NULL,credential_code text REFERENCES credentials(code),direction text NOT NULL CHECK(direction IN ('in','out')),allowed boolean NOT NULL,reason text NOT NULL,created_at timestamptz NOT NULL DEFAULT now());\nCREATE TABLE idempotency(id uuid PRIMARY KEY DEFAULT gen_random_uuid(),key text NOT NULL UNIQUE,payload text NOT NULL,event_id uuid NOT NULL UNIQUE REFERENCES access_events(id),created_at timestamptz NOT NULL DEFAULT now());".split(';'):
        if sql.strip(): op.execute(sql)
def downgrade():
    for sql in 'DROP TABLE idempotency; DROP TABLE access_events; DROP TABLE presence; DROP TABLE credentials;'.split(';'):
        if sql.strip(): op.execute(sql)

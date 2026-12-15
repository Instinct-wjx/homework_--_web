"""Initial comment schema."""
from alembic import op
import sqlalchemy as sa
revision='0001'
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
    op.create_table('visitors',sa.Column('id',sa.String(36),primary_key=True))
    op.create_table('admins',sa.Column('username',sa.String(64),primary_key=True),sa.Column('password_hash',sa.Text(),nullable=False))
    op.create_table('sessions',sa.Column('token_hash',sa.String(64),primary_key=True),sa.Column('visitor_id',sa.String(36),sa.ForeignKey('visitors.id'),nullable=False),sa.Column('admin_name',sa.String(64),sa.ForeignKey('admins.username')),sa.Column('csrf',sa.String(64),nullable=False),sa.Column('expires_at',sa.DateTime(timezone=True),nullable=False))
    op.create_table('comments',sa.Column('id',sa.String(36),primary_key=True),sa.Column('topic',sa.String(16),nullable=False),sa.Column('visitor_id',sa.String(36),sa.ForeignKey('visitors.id'),nullable=False),sa.Column('parent_id',sa.String(36),sa.ForeignKey('comments.id')),sa.Column('nickname',sa.String(32),nullable=False),sa.Column('content',sa.Text(),nullable=False),sa.Column('author',sa.Boolean(),nullable=False),sa.Column('hidden',sa.Boolean(),nullable=False),sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),sa.CheckConstraint('length(content) BETWEEN 1 AND 2000',name='comment_content_length'))
    op.create_index('comments_topic_time','comments',['topic','created_at'])
    op.create_table('rate_limits',sa.Column('key',sa.String(128),primary_key=True),sa.Column('count',sa.Integer(),nullable=False),sa.Column('resets_at',sa.DateTime(timezone=True),nullable=False))
def downgrade():
    for name in ['rate_limits','comments','sessions','admins','visitors']:op.drop_table(name)

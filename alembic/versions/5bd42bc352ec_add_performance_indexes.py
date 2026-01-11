"""add_performance_indexes

Revision ID: 5bd42bc352ec
Revises: 799dc8c1eece
Create Date: 2026-01-11 14:51:19.103546

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5bd42bc352ec'
down_revision: Union[str, Sequence[str], None] = '799dc8c1eece'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Добавляем индексы для таблицы applicants (оптимизация сортировки)
    op.create_index('ix_applicants_consent', 'applicants', ['consent'])
    op.create_index('ix_applicants_physics', 'applicants', ['physics'])
    op.create_index('ix_applicants_russian', 'applicants', ['russian'])
    op.create_index('ix_applicants_math', 'applicants', ['math'])
    op.create_index('ix_applicants_achievement', 'applicants', ['achievement'])
    op.create_index('ix_applicants_total', 'applicants', ['total'])

    # Добавляем индексы для таблицы applications (оптимизация фильтрации и JOIN)
    op.create_index('ix_applications_applicant_id', 'applications', ['applicant_id'])
    op.create_index('ix_applications_program', 'applications', ['program'])


def downgrade() -> None:
    """Downgrade schema."""
    # Удаляем индексы из таблицы applications
    op.drop_index('ix_applications_program', 'applications')
    op.drop_index('ix_applications_applicant_id', 'applications')

    # Удаляем индексы из таблицы applicants
    op.drop_index('ix_applicants_total', 'applicants')
    op.drop_index('ix_applicants_achievement', 'applicants')
    op.drop_index('ix_applicants_math', 'applicants')
    op.drop_index('ix_applicants_russian', 'applicants')
    op.drop_index('ix_applicants_physics', 'applicants')
    op.drop_index('ix_applicants_consent', 'applicants')

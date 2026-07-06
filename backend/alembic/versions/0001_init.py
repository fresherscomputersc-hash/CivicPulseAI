"""init

Revision ID: 0001_init
Revises: 
Create Date: 2026-07-06 14:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
import pgvector
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = '0001_init'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # Create zones table
    op.create_table(
        'zones',
        sa.Column('zone_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('lat', sa.Float(), nullable=False),
        sa.Column('lon', sa.Float(), nullable=False),
        sa.Column('population', sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint('zone_id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_zones_zone_id'), 'zones', ['zone_id'], unique=False)

    # Create departments table
    op.create_table(
        'departments',
        sa.Column('dept_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('contact_email', sa.String(length=255), nullable=True),
        sa.Column('sla_hours', sa.Integer(), nullable=False, server_default='48'),
        sa.PrimaryKeyConstraint('dept_id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_departments_dept_id'), 'departments', ['dept_id'], unique=False)

    # Create categories table
    op.create_table(
        'categories',
        sa.Column('category_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('default_department_id', sa.Integer(), sa.ForeignKey('departments.dept_id'), nullable=True),
        sa.PrimaryKeyConstraint('category_id'),
        sa.UniqueConstraint('name')
    )
    op.create_index(op.f('ix_categories_category_id'), 'categories', ['category_id'], unique=False)

    # Create complaints table
    op.create_table(
        'complaints',
        sa.Column('complaint_id', sa.Integer(), nullable=False),
        sa.Column('citizen_name', sa.String(length=150), nullable=True),
        sa.Column('citizen_contact', sa.String(length=150), nullable=True),
        sa.Column('raw_text', sa.Text(), nullable=False),
        sa.Column('image_url', sa.String(length=500), nullable=True),
        sa.Column('audio_url', sa.String(length=500), nullable=True),
        sa.Column('video_url', sa.String(length=500), nullable=True),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('subcategory', sa.String(length=100), nullable=True),
        sa.Column('urgency_score', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('sentiment', sa.String(length=50), server_default='neutral'),
        sa.Column('is_emergency', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('ai_summary', sa.String(length=500), nullable=True),
        sa.Column('status', sa.String(length=50), server_default='Open'),
        sa.Column('zone_id', sa.Integer(), sa.ForeignKey('zones.zone_id'), nullable=True),
        sa.Column('department_id', sa.Integer(), sa.ForeignKey('departments.dept_id'), nullable=True),
        sa.Column('lat', sa.Float(), nullable=True),
        sa.Column('lon', sa.Float(), nullable=True),
        sa.Column('source', sa.Enum('REAL', 'SYNTHETIC', 'LIVE', name='complaintsource'), nullable=False, server_default='LIVE'),
        sa.Column('duplicate_of_id', sa.Integer(), sa.ForeignKey('complaints.complaint_id'), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('resolved_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('complaint_id')
    )
    op.create_index(op.f('ix_complaints_complaint_id'), 'complaints', ['complaint_id'], unique=False)
    op.create_index(op.f('ix_complaints_category'), 'complaints', ['category'], unique=False)
    op.create_index(op.f('ix_complaints_status'), 'complaints', ['status'], unique=False)
    op.create_index(op.f('ix_complaints_created_at'), 'complaints', ['created_at'], unique=False)

    # Create complaint_status_log table
    op.create_table(
        'complaint_status_log',
        sa.Column('log_id', sa.Integer(), nullable=False),
        sa.Column('complaint_id', sa.Integer(), sa.ForeignKey('complaints.complaint_id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('changed_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('log_id')
    )
    op.create_index(op.f('ix_complaint_status_log_log_id'), 'complaint_status_log', ['log_id'], unique=False)

    # Create alerts table
    op.create_table(
        'alerts',
        sa.Column('alert_id', sa.Integer(), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('zone_id', sa.Integer(), sa.ForeignKey('zones.zone_id'), nullable=True),
        sa.Column('related_complaint_id', sa.Integer(), sa.ForeignKey('complaints.complaint_id'), nullable=True),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('severity', sa.String(length=50), server_default='high'),
        sa.Column('acknowledged', sa.Boolean(), server_default='false'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('alert_id')
    )
    op.create_index(op.f('ix_alerts_alert_id'), 'alerts', ['alert_id'], unique=False)
    op.create_index(op.f('ix_alerts_created_at'), 'alerts', ['created_at'], unique=False)

    # Create forecasts table
    op.create_table(
        'forecasts',
        sa.Column('forecast_id', sa.Integer(), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=False),
        sa.Column('zone_id', sa.Integer(), sa.ForeignKey('zones.zone_id'), nullable=False),
        sa.Column('forecast_date', sa.DateTime(), nullable=False),
        sa.Column('predicted_count', sa.Float(), nullable=False),
        sa.Column('actual_count', sa.Float(), nullable=True),
        sa.Column('model_version', sa.String(length=50), server_default='prophet-v1'),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('forecast_id')
    )
    op.create_index(op.f('ix_forecasts_forecast_id'), 'forecasts', ['forecast_id'], unique=False)
    op.create_index(op.f('ix_forecasts_category'), 'forecasts', ['category'], unique=False)
    op.create_index(op.f('ix_forecasts_zone_id'), 'forecasts', ['zone_id'], unique=False)
    op.create_index(op.f('ix_forecasts_forecast_date'), 'forecasts', ['forecast_date'], unique=False)

    # Create policy_docs table
    op.create_table(
        'policy_docs',
        sa.Column('doc_id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('source', sa.String(length=100), server_default='synthetic'),
        sa.PrimaryKeyConstraint('doc_id')
    )
    op.create_index(op.f('ix_policy_docs_doc_id'), 'policy_docs', ['doc_id'], unique=False)

    # Create policy_chunks table
    op.create_table(
        'policy_chunks',
        sa.Column('chunk_id', sa.Integer(), nullable=False),
        sa.Column('doc_id', sa.Integer(), sa.ForeignKey('policy_docs.doc_id', ondelete='CASCADE'), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('embedding', Vector(1024), nullable=True),
        sa.PrimaryKeyConstraint('chunk_id')
    )
    op.create_index(op.f('ix_policy_chunks_chunk_id'), 'policy_chunks', ['chunk_id'], unique=False)


def downgrade() -> None:
    op.drop_table('policy_chunks')
    op.drop_table('policy_docs')
    op.drop_table('forecasts')
    op.drop_table('alerts')
    op.drop_table('complaint_status_log')
    op.drop_table('complaints')
    op.drop_table('categories')
    op.drop_table('departments')
    op.drop_table('zones')

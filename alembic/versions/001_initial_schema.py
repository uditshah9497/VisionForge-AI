"""Initial schema creation

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create datasets table
    op.create_table(
        'datasets',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('domain', sa.String(100), nullable=True),
        sa.Column('image_family', sa.String(100), nullable=True),
        sa.Column('num_scenes', sa.Integer, nullable=False),
        sa.Column('num_questions', sa.Integer, default=0),
        sa.Column('difficulty', sa.String(50), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, default='created'),
        sa.Column('seed', sa.Integer, nullable=False),
        sa.Column('is_demo', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('updated_at', sa.DateTime, nullable=False),
    )

    # Create questions table
    op.create_table(
        'questions',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('dataset_id', sa.String(36), sa.ForeignKey('datasets.id'), nullable=False),
        sa.Column('question_text', sa.String(1000), nullable=False),
        sa.Column('category', sa.String(100), nullable=False),
        sa.Column('difficulty', sa.String(50), nullable=False),
        sa.Column('expected_answer', sa.String(1000), nullable=False),
        sa.Column('answer_type', sa.String(50), nullable=False),
        sa.Column('image_path', sa.String(255), nullable=True),
        sa.Column('status', sa.String(50), nullable=False, default='validated'),
        sa.Column('created_at', sa.DateTime, nullable=False),
    )

    # Create evaluation_runs table
    op.create_table(
        'evaluation_runs',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('dataset_id', sa.String(36), sa.ForeignKey('datasets.id'), nullable=False),
        sa.Column('model_name', sa.String(100), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('status', sa.String(50), nullable=False, default='running'),
        sa.Column('total_questions', sa.Integer, nullable=False),
        sa.Column('completed_questions', sa.Integer, default=0),
        sa.Column('accuracy', sa.Float, nullable=True),
        sa.Column('precision', sa.Float, nullable=True),
        sa.Column('recall', sa.Float, nullable=True),
        sa.Column('f1_score', sa.Float, nullable=True),
        sa.Column('total_cost', sa.Float, default=0.0),
        sa.Column('total_tokens', sa.Integer, default=0),
        sa.Column('results_json', sa.String, nullable=True),
        sa.Column('is_demo', sa.Boolean, default=True),
        sa.Column('created_at', sa.DateTime, nullable=False),
        sa.Column('completed_at', sa.DateTime, nullable=True),
    )

    # Create evaluation_tasks table
    op.create_table(
        'evaluation_tasks',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('run_id', sa.String(36), sa.ForeignKey('evaluation_runs.id'), nullable=False),
        sa.Column('question_id', sa.String(36), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('model_response', sa.String(2000), nullable=True),
        sa.Column('expected_answer', sa.String(1000), nullable=False),
        sa.Column('is_correct', sa.Boolean, nullable=True),
        sa.Column('response_time_ms', sa.Float, nullable=True),
        sa.Column('tokens_used', sa.Integer, default=0),
        sa.Column('created_at', sa.DateTime, nullable=False),
    )

    # Create blind_spot_pairs table
    op.create_table(
        'blind_spot_pairs',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('base_question_id', sa.String(36), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('perturbed_question_id', sa.String(36), sa.ForeignKey('questions.id'), nullable=False),
        sa.Column('perturbation_type', sa.String(100), nullable=False),
        sa.Column('model_name', sa.String(100), nullable=False),
        sa.Column('provider', sa.String(50), nullable=False),
        sa.Column('base_correct', sa.Boolean, nullable=False),
        sa.Column('perturbed_correct', sa.Boolean, nullable=False),
        sa.Column('failure_significance', sa.Float, nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False),
    )

    # Create reports table
    op.create_table(
        'reports',
        sa.Column('id', sa.String(36), nullable=False, primary_key=True),
        sa.Column('run_id', sa.String(36), sa.ForeignKey('evaluation_runs.id'), nullable=False),
        sa.Column('report_format', sa.String(50), nullable=False),
        sa.Column('file_path', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False),
    )

    # Create indices
    op.create_index('idx_dataset_name', 'datasets', ['name'])
    op.create_index('idx_question_dataset', 'questions', ['dataset_id'])
    op.create_index('idx_question_category', 'questions', ['category'])
    op.create_index('idx_evaluation_run_dataset', 'evaluation_runs', ['dataset_id'])
    op.create_index('idx_evaluation_task_run', 'evaluation_tasks', ['run_id'])
    op.create_index('idx_report_run', 'reports', ['run_id'])


def downgrade() -> None:
    # Drop indices
    op.drop_index('idx_report_run')
    op.drop_index('idx_evaluation_task_run')
    op.drop_index('idx_evaluation_run_dataset')
    op.drop_index('idx_question_category')
    op.drop_index('idx_question_dataset')
    op.drop_index('idx_dataset_name')

    # Drop tables
    op.drop_table('reports')
    op.drop_table('blind_spot_pairs')
    op.drop_table('evaluation_tasks')
    op.drop_table('evaluation_runs')
    op.drop_table('questions')
    op.drop_table('datasets')

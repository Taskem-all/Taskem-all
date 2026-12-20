import datetime

import sqlalchemy as sa
import sqlalchemy.orm as saorm

import taskem_all.database as db

priority_low = 1
priority_medium = 2
priority_high = 3


class Project(db.Base):
    __tablename__ = "projects"

    id: saorm.Mapped[int] = saorm.mapped_column(primary_key=True)
    name: saorm.Mapped[str] = saorm.mapped_column(sa.String(100))


class Task(db.Base):
    __tablename__ = "tasks"

    id: saorm.Mapped[int] = saorm.mapped_column(primary_key=True)
    title: saorm.Mapped[str] = saorm.mapped_column(sa.String(100))
    notes: saorm.Mapped[str] = saorm.mapped_column(sa.Text, default="")
    priority: saorm.Mapped[int] = saorm.mapped_column(default=priority_medium)
    due_date: saorm.Mapped[datetime.date | None] = saorm.mapped_column(default=None)
    done: saorm.Mapped[bool] = saorm.mapped_column(default=False)
    in_progress: saorm.Mapped[bool] = saorm.mapped_column(default=False)
    project_id: saorm.Mapped[int | None] = saorm.mapped_column(
        sa.ForeignKey("projects.id", ondelete="SET NULL"),
        default=None,
    )
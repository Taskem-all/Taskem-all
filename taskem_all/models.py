import datetime

import sqlalchemy
import sqlalchemy.orm

import taskem_all.database as db

priority_low = 1
priority_medium = 2
priority_high = 3


class Project(db.Base):
    __tablename__ = "projects"

    id: sqlalchemy.orm.Mapped[int] = sqlalchemy.orm.mapped_column(primary_key=True)
    name: sqlalchemy.orm.Mapped[str] = sqlalchemy.orm.mapped_column(sqlalchemy.String(100))


class Task(db.Base):
    __tablename__ = "tasks"

    id: sqlalchemy.orm.Mapped[int] = sqlalchemy.orm.mapped_column(primary_key=True)
    title: sqlalchemy.orm.Mapped[str] = sqlalchemy.orm.mapped_column(sqlalchemy.String(100))
    notes: sqlalchemy.orm.Mapped[str] = sqlalchemy.orm.mapped_column(sqlalchemy.Text, default="")
    priority: sqlalchemy.orm.Mapped[int] = sqlalchemy.orm.mapped_column(default=priority_medium)
    due_date: sqlalchemy.orm.Mapped[datetime.date | None] = sqlalchemy.orm.mapped_column(
        default=None)
    done: sqlalchemy.orm.Mapped[bool] = sqlalchemy.orm.mapped_column(default=False)
    project_id: sqlalchemy.orm.Mapped[int | None] = sqlalchemy.orm.mapped_column(
        sqlalchemy.ForeignKey("projects.id", ondelete="SET NULL"),
        default=None)
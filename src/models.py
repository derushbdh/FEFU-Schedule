from sqlalchemy import ForeignKey
from sqlalchemy import String, Date, Time
from datetime import date, time
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db import Base


class Group(Base):
    __tablename__ = 'groups'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)

    users: Mapped[list['User']] = relationship(back_populates='group')
    lessons: Mapped[list['Lesson']] = relationship(back_populates='lessons')


class Lesson(Base):
    __tablename__ = 'lessons'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id'), index=True)

    subject: Mapped[str] = mapped_column(index=True)
    lesson_type: Mapped[str] = mapped_column()
    teacher: Mapped[str] = mapped_column()
    room: Mapped[str] = mapped_column()
    subgroup: Mapped[int | None] = mapped_column()

    lesson_date: Mapped[date] = mapped_column(Date)
    start_time: Mapped[time] = mapped_column(Time)
    end_time: Mapped[time] = mapped_column(Time)

    group: Mapped['Group'] = relationship(back_populates='lessons')


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column()
    hashed_password: Mapped[str] = mapped_column()

    group_id: Mapped[int] = mapped_column(ForeignKey('groups.id'), nullable=True)

    group: Mapped['Group'] = relationship(back_populates='users')
    settings: Mapped['NotificationSettings'] = relationship(
        back_populates='user',
        uselist=False,
        cascade='all, delete-orphan',
    )


class NotificationSettings(Base):
    __tablename__ = 'notification_settings'

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))

    remind_minutes_before: Mapped[int] = mapped_column(default=15)
    is_sound_enabled: Mapped[bool] = mapped_column(default=True)
    volume: Mapped[int] = mapped_column(default=80)
    melody_name: Mapped[str] = mapped_column(default='default')

    user: Mapped['User'] = relationship(back_populates='settings')

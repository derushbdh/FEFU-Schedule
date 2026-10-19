from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
import httpx
from datetime import datetime, timedelta, timezone

from src.models import User, Lesson


async def get_user_by_id(user_id: int, db: AsyncSession) -> User | None:
    return await db.scalar(select(User).where(User.id == user_id))


async def get_user_by_email(email: str, db: AsyncSession) -> User | None:
    return await db.scalar(select(User).where(User.email == email))


async def parse_schedule(user: User, db: AsyncSession):

    vl_tz = timezone(timedelta(hours=10))
    now = datetime.now(vl_tz)

    monday = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)

    start_utc = monday.astimezone(timezone.utc)
    end_utc = start_utc + timedelta(days=6)

    start_str = start_utc.strftime('%Y-%m-%dT%H:%M:%S.000Z')
    end_str = end_utc.strftime('%Y-%m-%dT%H:%M:%S.000Z')

    url = "https://univer.dvfu.ru/schedule/get"

    params = {
        'type': 'agendaWeek',
        'start': start_str,
        'end': end_str,
        'groups[]': user.group_id,
        'ppsGuid': '',
        'facilityId': 0,
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    }

    async with httpx.AsyncClient(
        params=params,
        headers = headers,
        follow_redirects=True,
    ) as client:
        response = await client.get(url)

    data = response.json()
    events = data.get('events', [])

    await db.execute(
        delete(Lesson).where(
            Lesson.group_id == user.group_id,
            Lesson.lesson_date >= monday.date(),
            Lesson.lesson_date <= (monday + timedelta(days=6)).date(),
        )
    )

    lessons = []
    for event in events:
        start_dt = datetime.fromisoformat(event['start'])
        end_dt = datetime.fromisoformat(event['end'])

        lesson = Lesson(
            group_id=user.group_id,
            subject=event.get('title', '') or '',
            lesson_type=event.get('pps_load') or '',
            teacher=event.get('teacher') or '',
            room=event.get('classroom') or '',
            subgroup=int(event['subgroup']) if event.get('subgroup') else None,
            lesson_date = start_dt.date(),
            start_time=start_dt.time(),
            end_time=end_dt.time(),
        )

        lessons.append(lesson)

    db.add_all(lessons)
    await db.commit()

    return lessons

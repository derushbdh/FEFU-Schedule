from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import User
from src.db import get_db
from src.crud import parse_schedule, get_user_by_email
from src.auth import get_current_user, create_access_token, verify_password
from src.schemas import UserLogin


app = FastAPI(title='FEFU Schedule API')


@app.post('/login')
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db),
):
    user = await get_user_by_email(user_data.email, db)
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail='Invalid email or password',
        )

    access_token = create_access_token(data={'user_id': user.id})

    return {
        'access_token': access_token,
        'token_type': 'bearer',
    }


@app.get('/schedule')
async def get_schedule(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    schedule = await parse_schedule(current_user, db)
    return schedule
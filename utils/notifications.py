import asyncio
from typing import List
from models.project_member import ProjectMember


async def send_notification(email: str, message: str):
    await asyncio.sleep(5)
    print(f"[NOTIFY] To: {email} | {message}")


async def notify_users_parallel(members: List[ProjectMember], message: str):
    tasks = []

    for member in members:
        if member.user and member.user.email:
            tasks.append(
                send_notification(member.user.email, message)
            )

    await asyncio.gather(*tasks)

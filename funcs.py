from pyrogram.types import ReplyParameters
import asyncio
from sys import prefix
from config import OWNER_ID

async def transfer_message(client, message, topic_id):
    user = f"{message.from_user.full_name if message.from_user else message.sender_chat.title}: "

    if message.text:
        sent = await client.send_message(OWNER_ID, f"{user}{message.text.html}",
                                         message_thread_id=topic_id)
    else:
        sent = await message.copy(OWNER_ID, caption=f"{user}{message.caption.html if message.caption else ''}",
                                  message_thread_id=topic_id)

    return sent

async def transfer_reply(client, message, topic_id, reply_id):
    user = f"{message.from_user.full_name if message.from_user else message.sender_chat.title}: "

    if message.text:
        sent = await client.send_message(OWNER_ID, f"{user}{message.text.html}",
                                         message_thread_id=topic_id,
                                         reply_parameters=ReplyParameters(message_id=reply_id))
    else:
        sent = await message.copy(OWNER_ID, caption=f"{user}{message.caption.html if message.caption else ''}",
                                  message_thread_id=topic_id,
                                  reply_parameters=ReplyParameters(message_id=reply_id))

    return sent

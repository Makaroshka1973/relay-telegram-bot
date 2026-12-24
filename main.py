from pyrogram import Client, filters
from pyrogram.types import ReplyParameters
import logging
import asyncio

from pyrogram.types.input_message_content import reply_parameters

from config import BOT_TOKEN, API_ID, API_HASH, OWNER_ID, BOT_NAME, LOGLEVEL, STATE_DIR
from funcs import transfer_message, transfer_reply
import db

db.init_db()

# configuring logger
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(BOT_NAME)
logger.setLevel(getattr(logging, LOGLEVEL, logging.INFO))



# creating pyrogramm app object
app = Client(BOT_NAME, bot_token=BOT_TOKEN, api_id=API_ID, api_hash=API_HASH, workdir=STATE_DIR)
logger.info("Started!")


@app.on_message(filters.command("start") & filters.chat(OWNER_ID) & filters.incoming)
async def start_message(client, message):
    logger.debug("Got /start")
    await message.reply("Hi!\nAdd a chat with /add <chat_id>")

    
@app.on_message(filters.command("add") & filters.chat(OWNER_ID) & filters.incoming)
async def add_chat(client, message):
    logger.debug("Got /add")
    try:
        chat_id = int(message.text.split()[1])
    except Exception as e:
        await message.reply(f"Failed to get chat id from command:\n{e}")
        return -1
        
    chat = await app.get_chat(chat_id)

    topic = await app.create_forum_topic(chat_id=OWNER_ID, name=chat.title)

    db.add_chat(chat_id, topic.message_thread_id)

    logger.info(f"Added chat \"{chat.title}\" ({chat_id})")
    await message.reply("Added chat")

@app.on_message(filters.command("remove") & filters.chat(OWNER_ID) & filters.incoming)
async def remove_chat(client, message):
    logger.debug("Got /remove")
    if message.message_thread_id:
        topic_id = message.message_thread_id
        chat_id = db.get_chat_by_topic(topic_id)

    else:
        try:
            chat_id = int(message.text.split()[1])
        except Exception as e:
            await message.reply(f"Failed to get chat id from command:\n{e}")
            return -1
        topic_id = db.get_topic_by_chat(chat_id)

    db.remove_chat(chat_id)
    await app.delete_forum_topic(OWNER_ID, topic_id)
    logger.info(f"Removed chat {chat_id}")


@app.on_message(filters.command("block") & filters.chat(OWNER_ID) & filters.incoming)
async def block_chat(client, message):
    logger.debug("Got /block")
    if message.message_thread_id:
        chat_id = db.get_chat_by_topic(message.message_thread_id)
    else:
        try:
            chat_id = int(message.text.split()[1])
        except Exception as e:
            await message.reply(f"Failed to get chat id from command:\n{e}")
            return -1

    db.block_chat(chat_id)
    await message.reply(f"Blocked chat {chat_id}")
    logger.info(f"Blocked chat {chat_id}")

@app.on_message(filters.command("unblock") & filters.chat(OWNER_ID) & filters.incoming)
async def unblock_chat(client, message):
    logger.debug("Got /unblock")
    if message.message_thread_id:
        chat_id = db.get_chat_by_topic(message.message_thread_id)
    else:
        try:
            chat_id = int(message.text.split()[1])
        except Exception as e:
            await message.reply(f"Failed to get chat id from command:\n{e}")
            return -1

    db.unblock_chat(chat_id)
    await message.reply(f"Unblocked chat {chat_id}")
    logger.info(f"Unblocked chat {chat_id}")


@app.on_message(filters.chat(OWNER_ID) & filters.incoming)
async def relay_from_owner(client, message):
    if message.message_thread_id:
        logger.debug("Got message from owner to forward")
        
        chat_id = db.get_chat_by_topic(message.message_thread_id)

        # if message is reply, reply in chat also
        if not message.reply_to_message.forum_topic_created:
            logger.debug("Message is reply")
            private_id = message.reply_to_message_id
            public_id = db.get_message_public_by_private(private_id)
  
            sent_message = await message.copy(chat_id, message_thread_id=0,
                                              reply_parameters=ReplyParameters(message_id=public_id))

        else:
            sent_message = await app.copy_message(chat_id, OWNER_ID, message.id)

        db.add_message(message.id, sent_message.id, chat_id)

@app.on_message(~filters.chat(OWNER_ID) & filters.incoming)
async def relay_chat_to_owner(client, message):

    if db.is_blocked_chat(message.chat.id):
        return
    
    logger.debug("Got message from chat to forward")

    chat_id = message.chat.id

    chats = db.get_all_chats()

    # if chat exists
    if (chat_id,) in chats:
        topic_id = db.get_topic_by_chat(chat_id)

        if message.reply_to_message:
            logger.debug("Message is reply")
            public_id = message.reply_to_message_id
            private_id = db.get_message_private_by_public(public_id, chat_id)
            
            sent_message = await transfer_reply(client, message, topic_id, private_id)

        else:
            sent_message = await transfer_message(client, message, topic_id)
        
        db.add_message(sent_message.id, message.id, chat_id)

    # add chat
    else:
        topic = await app.create_forum_topic(chat_id=OWNER_ID, name=message.chat.title or message.chat.full_name)

        db.add_chat(chat_id, topic.message_thread_id)

        logger.info(f"Added chat \"{message.chat.title or message.chat.full_name}\" ({chat_id})")

        sent_message = await transfer_message(client, message, topic.message_thread_id)
        
        db.add_message(sent_message.id, message.id, chat_id)

@app.on_message_reaction_updated(filters.chat(OWNER_ID))
async def relay_owner_reaction(client, update):
    logger.debug("Got reaction from owner")

    private_id = update.message_id
    public_id = db.get_message_public_by_private(private_id)

    message = await app.get_messages(OWNER_ID, private_id)
    topic_id = message.message_thread_id
    
    chat_id = db.get_chat_by_topic(topic_id)

    await app.set_reaction(chat_id, public_id, reaction=update.new_reaction)
    

app.run()

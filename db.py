import sqlite3
import os
from config import DB_PATH


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # create chats table
    c.execute('''
    CREATE TABLE IF NOT EXISTS chats (
        chat_id INTEGER PRIMARY KEY,
        topic_id INTEGER NOT NULL UNIQUE
    );
    ''')

    # create messages table
    c.execute('''
    CREATE TABLE IF NOT EXISTS messages (
        private_id INTEGER PRIMARY KEY,
        public_id INTEGER NOT NULL,
        chat_id INTEGER NOT NULL
    );
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS blocked (
        chat_id INTEGER PRIMARY KEY
    );
    ''')

    conn.commit()
    conn.close()

# chats methods    
def add_chat(chat_id: int, topic_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # add chat to db
    c.execute('''
    INSERT INTO chats (chat_id, topic_id) VALUES (?, ?)
    ''', (chat_id, topic_id))

    conn.commit()
    conn.close()

def remove_chat(chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # remove chat from db
    c.execute('''
    DELETE FROM chats WHERE chat_id = ?
    ''', (chat_id,))

    conn.commit()
    conn.close()

def get_chat_by_topic(topic_id: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # get chat_id from topic_id
    c.execute('''
    SELECT chat_id FROM chats WHERE topic_id = ?
    ''', (topic_id,))

    chat_id = c.fetchone()[0]
    conn.close()

    return chat_id

def get_topic_by_chat(chat_id: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # get topic_id from chat_id
    c.execute('''
    SELECT topic_id FROM chats WHERE chat_id = ?
    ''', (chat_id,))

    topic_id = c.fetchone()[0]
    conn.close()

    return topic_id

def get_all_chats() -> list:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # get all chat_ids
    c.execute('''
    SELECT chat_id FROM chats
    ''')

    chat_ids = c.fetchall()
    conn.close()

    return chat_ids

def block_chat(chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # add chat to blocked table
    c.execute('''
    INSERT INTO blocked (chat_id) VALUES (?)
    ''', (chat_id,))

    conn.commit()
    conn.close()

def unblock_chat(chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # remove chat from blocked table
    c.execute('''
    DELETE FROM blocked WHERE chat_id = ?
    ''', (chat_id,))

    conn.commit()
    conn.close()

def is_blocked_chat(chat_id: int) -> bool:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # check if chat is in blocked table
    c.execute('''
    SELECT EXISTS(SELECT 1 FROM blocked WHERE chat_id = ?)
    ''', (chat_id,))

    exists = c.fetchone()[0] == 1
    conn.close()

    return exists
    

# messages methods
def add_message(private_id: int, public_id: int, chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # add message to db
    c.execute('''
    INSERT INTO messages (private_id, public_id, chat_id) VALUES (?, ?, ?)
    ''', (private_id, public_id, chat_id))

    conn.commit()
    conn.close()

def get_message_public_by_private(private_id: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # get public message id from private id
    c.execute('''
    SELECT public_id FROM messages WHERE private_id = ?
    ''', (private_id,))

    public_id = c.fetchone()[0]
    conn.close()

    return public_id

def get_message_private_by_public(public_id: int, chat_id: int) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # get private message id from public id and chat id
    c.execute('''
    SELECT private_id FROM messages WHERE chat_id = ? AND public_id = ?
    ''', (chat_id, public_id))

    private_id = c.fetchone()[0]
    conn.close()

    return private_id


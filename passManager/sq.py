from paths import DB_PATH
import sqlite3 as sq3


class DuplicateEntryError(Exception):
    pass


class DuplicateEntriesError(Exception):
    pass


def createTable():
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS movie("
            "tag TEXT NOT NULL, log TEXT NOT NULL, pass TEXT NOT NULL, "
            "UNIQUE(tag, log))"
        )
        con.commit()
    finally:
        con.close()


def ensureUniqueEntries():
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute(
            "SELECT 1 FROM sqlite_master "
            "WHERE type='table' AND name='movie'"
        )
        if cur.fetchone() is None:
            raise sq3.DatabaseError("В базе отсутствует таблица movie")
        cur.execute(
            "SELECT COUNT(*) FROM ("
            "SELECT 1 FROM movie GROUP BY tag, log HAVING COUNT(*) > 1"
            ")"
        )
        duplicate_groups = cur.fetchone()[0]
        if duplicate_groups:
            raise DuplicateEntriesError(
                f"В базе найдены повторяющиеся пары «тег + логин» ({duplicate_groups}). "
                "Данные не изменены. Разрешите дубликаты и запустите приложение снова."
            )

        cur.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_movie_tag_log "
            "ON movie(tag, log)"
        )
        con.commit()
    finally:
        con.close()


def addElement(data):
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.executemany("INSERT INTO movie VALUES(?, ?, ?)", data)
        con.commit()
    except sq3.IntegrityError as exc:
        con.rollback()
        raise DuplicateEntryError(
            "Запись с таким тегом и логином уже существует"
        ) from exc
    finally:
        con.close()

def removeElement(tag, log):
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute("DELETE FROM movie WHERE tag = ? AND log = ?", (tag, log))
        con.commit()
        return cur.rowcount > 0
    finally:
        con.close()

def findTag(tag):
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute("SELECT tag, log FROM movie WHERE tag = ?", (tag,))
        return cur.fetchall()
    finally:
        con.close()

def findPass(tag, log):
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute("SELECT pass FROM movie WHERE tag = ? AND log = ?", (tag, log))
        result = cur.fetchone()
        return result[0] if result else None
    finally:
        con.close()

def editPass(newPass, log):
    con = sq3.connect(DB_PATH)
    try:
        cur = con.cursor()
        cur.execute("UPDATE movie SET pass = ? WHERE log = ?", (newPass, log))
        con.commit()
        return cur.rowcount > 0
    finally:
        con.close()

def editLog(newLog, log):
    con = sq3.connect(DB_PATH)
    try:
        con.execute("UPDATE movie SET log = ? WHERE log = ?", (newLog, log))
        con.commit()
        return True
    finally:
        con.close()

def clearTable():
    con = sq3.connect(DB_PATH)
    try:
        con.execute("DELETE FROM movie")
        con.commit()
    finally:
        con.close()

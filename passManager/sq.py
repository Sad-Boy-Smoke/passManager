from paths import DB_PATH
import sqlite3 as sq3

def createTable():
    con = sq3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("CREATE TABLE movie(tag, log, pass)")
    con.commit()
    con.close()

def addElement(data):
    con = sq3.connect(DB_PATH)
    cur = con.cursor()
    cur.executemany("INSERT INTO movie VALUES(?, ?, ?)", data)
    con.commit()
    con.close()

def removeElement(log):
    con = sq3.connect(DB_PATH)
    cur =con.cursor()
    cur.execute("DELETE FROM movie WHERE log = ?", (log, ))
    con.commit()
    con.close()
    return True

def findTag(tag):
    con = sq3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT tag, log FROM movie WHERE tag = ?", (tag, ))
    result = cur.fetchall()
    con.commit()
    con.close()    
    return result

def findPass(tag, log):
    con = sq3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("SELECT pass FROM movie WHERE tag = ? AND log = ?", (tag, log))
    result = cur.fetchone()
    con.close()
    return result[0] if result else None

def editPass(newPass, log):
    con = sq3.connect(DB_PATH)
    cur = con.cursor()

    cur.execute("UPDATE movie SET pass = ? WHERE LOG = ?", (newPass, log))
    con.commit()
    con.close()
    return True

def editLog(newLog, log):
    con = sq3.connect(DB_PATH)
    con.cursor()
    con.execute("UPDATE movie SET log = ? WHERE log = ?", (newLog, log))
    con.commit()
    con.close()

def clearTable():
    con = sq3.connect(DB_PATH)
    con.cursor()
    con.execute("DELETE FROM movie")
    con.commit()
    con.close()


print(findTag('steam'))

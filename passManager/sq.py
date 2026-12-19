import sqlite3 as sq3

def createTable():
    con = sq3.connect('data/secretPass.db')
    cur = con.cursor()
    cur.execute("CREATE TABLE movie(tag, log, pass)")
    con.commit()
    con.close()

def addElement(data):
    con = sq3.connect('data/secretPass.db')
    cur = con.cursor()
    cur.executemany("INSERT INTO movie VALUES(?, ?, ?)", data)
    con.commit()
    con.close()

def removeElement(log):
    con = sq3.connect("data/secretPass.db")
    cur =con.cursor()
    cur.execute("DELETE FROM movie WHERE log = ?", (log, ))
    con.commit()
    con.close()
    return True

def findTag(tag):
    con = sq3.connect("data/secretPass.db")
    cur = con.cursor()
    cur.execute("SELECT tag, log, pass FROM movie WHERE tag = ?", (tag, ))
    result = cur.fetchall()
    con.commit()
    con.close()    
    return result

def editPass(newPass, log):
    con = sq3.connect("data/secretPass.db")
    cur = con.cursor()

    cur.execute("UPDATE movie SET pass = ? WHERE LOG = ?", (newPass, log))
    con.commit()
    con.close()
    return True

def editLog(newLog, log):
    con = sq3.connect("data/secretPass.db")
    con.cursor()
    con.execute("UPDATE movie SET log = ? WHERE log = ?", (newLog, log))
    con.commit()
    con.close()

def clearTable():
    con = sq3.connect("data/secretPass.db")
    con.cursor()
    con.execute("DELETE FROM movie")
    con.commit()
    con.close()


# print(findTag('steam')[0][0])
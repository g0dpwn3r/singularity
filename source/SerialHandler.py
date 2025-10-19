import MySQLdb
import hashlib

class SerialHandler:
    dbHost = "localhost"
    dbUser = "root"
    dbPass = ""
    dbDatabase = "singularity"
    db = None
    userId = ""
    ret = False

    def __init__(self, serial, userId):
        self.userId = userId
        self.db = MySQLdb.connect(self.dbHost, self.dbUser, self.dbPass, self.dbDatabase)
        self.GetSerial(serial)

    def GetSerial(self, serial):
        cursor = self.db.cursor()
        sql = "SElECT serial FROM serials WHERE ID = '%s'" % (self.userId)
        try:
            cursor.execute(sql)
            results = cursor.fetchall()
            dbSerial = ""
            for row in results:
                dbSerial = row[0]

            print(hashlib.sha512(serial).hexdigest())
            print dbSerial
            if hashlib.sha512(serial).hexdigest() == dbSerial:
                self.ret = True
            else:
                self.ret = False

        except (MySQLdb.Error, MySQLdb.Warning) as e:
            print(e)
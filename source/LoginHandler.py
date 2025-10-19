import MySQLdb
import tempfile
import hashlib

class LoginHandler:

    dbHost = "localhost"
    dbUser = "root"
    dbPass = ""
    dbDatabase = "singularity"
    db = None
    ErrorMsg = list()
    ret = None
    userID = ""

    def __init__(self, email, password):
        self.db = MySQLdb.connect(self.dbHost, self.dbUser, self.dbPass, self.dbDatabase)
        self.getLogin(email, password)


    def getLogin(self, email, password):
        cursor = self.db.cursor()
        sql = "SELECT * FROM user WHERE email = '%s'" % (email)
        try:
            cursor.execute(sql)
            results = cursor.fetchall()
            dbUsername = ""
            dbPassword = ""
            dbSalt = ""
            for row in results:
                self.userID = row[0]
                dbUsername = row[1]
                dbPassword = row[2]
                dbSalt = row[3]

            if(email == dbUsername):
                if hashlib.sha512(password + dbSalt).hexdigest() == dbPassword:
                    self.ret = True
                    return self.ret
                else:
                    self.ret = False
                    return self.ret
            else:
                self.ret = False
                return self.ret


        except (MySQLdb.Error, MySQLdb.Warning) as e:
            print(e)

    def __repr__(self):
        return repr(self.ret)

import mysql.connector

db_settings = {

    'host' : 'localhost' ,
    'user' : 'root' ,
    'password' : 'teja' ,
    'database' :  'skills_tutorial_db'

}


def get_connetion () :
    connection = mysql.connector.connect(
                                            host = db_settings['host'] ,
                                            user = db_settings['user'] ,
                                            password = db_settings['password'] ,
                                            database = db_settings['database']
    )
    return connection


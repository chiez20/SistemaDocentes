import pyodbc

SQL_SERVER_NAME = "localhost\SQLEXPRESS"  
SQL_DATABASE_NAME = "SoporteColegio"


def get_connection():
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        f"SERVER={SQL_SERVER_NAME};"
        f"DATABASE={SQL_DATABASE_NAME};"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str)


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Computadoras' AND xtype='U')
        CREATE TABLE Computadoras (
            Id INT IDENTITY(1,1) PRIMARY KEY,
            Codigo NVARCHAR(50) UNIQUE NOT NULL,
            Laboratorio NVARCHAR(100) NOT NULL,
            Componentes NVARCHAR(MAX) NULL
        )
        """
    )

    cursor.execute(
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='Tickets' AND xtype='U')
        CREATE TABLE Tickets (
            Id INT IDENTITY(1,1) PRIMARY KEY,
            Computadora_Codigo NVARCHAR(50) NOT NULL,
            Laboratorio NVARCHAR(100) NOT NULL,
            Descripcion NVARCHAR(MAX) NOT NULL,
            Profesor NVARCHAR(100) NULL,
            Prioridad NVARCHAR(20) NOT NULL,
            Estado NVARCHAR(20) NOT NULL,
            Fecha DATETIME NOT NULL
        )
        """
    )

    conn.commit()
    conn.close()

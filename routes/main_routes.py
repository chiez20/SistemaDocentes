from flask import Blueprint, render_template
from db.database import get_connection

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM Tickets")
    total = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM Tickets WHERE Estado = 'Pendiente'")
    pendientes = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM Tickets WHERE Estado = 'En revisión'")
    en_revision = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM Tickets WHERE Estado = 'Solucionado'")
    solucionados = cur.fetchone()[0]

    cur.execute(
        """
        SELECT Computadora_Codigo, COUNT(*) AS Total
        FROM Tickets
        GROUP BY Computadora_Codigo
        ORDER BY Total DESC
        """
    )
    top = cur.fetchall()

    cur.execute(
        """
        SELECT Id, Fecha, Laboratorio, Computadora_Codigo, Estado, Descripcion
        FROM Tickets
        ORDER BY Fecha DESC
        OFFSET 0 ROWS FETCH NEXT 10 ROWS ONLY
        """
    )
    ultimos = cur.fetchall()

    conn.close()

    return render_template(
        "index.html",
        total=total,
        pendientes=pendientes,
        en_revision=en_revision,
        solucionados=solucionados,
        top=top,
        ultimos=ultimos,
    )

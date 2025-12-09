from flask import Blueprint, render_template, request, redirect, url_for, send_from_directory, flash, session
from datetime import datetime
from db.database import get_connection
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os



tickets_bp = Blueprint("tickets", __name__)


# Carpeta donde se guardan los PDFs
PDF_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tickets_pdfs")
os.makedirs(PDF_FOLDER, exist_ok=True)


def generar_pdf_ticket(ticket_id, laboratorio, codigo, descripcion):
    """Genera un PDF simple para el ticket."""
    nombre_archivo = f"ticket_{ticket_id}.pdf"
    ruta_archivo = os.path.join(PDF_FOLDER, nombre_archivo)

    c = canvas.Canvas(ruta_archivo, pagesize=letter)
    text = c.beginText(50, 750)

    text.textLine("TICKET DE SOPORTE TECNICO - COLEGIO")
    text.textLine("-----------------------------------")
    text.textLine("")
    text.textLine("")
    text.textLine(f"ID Ticket: {ticket_id}")
    text.textLine("")
    text.textLine(f"Laboratorio: {laboratorio}")
    text.textLine(f"ID Computadora: {codigo}")
    text.textLine("")
    text.textLine("Problema reportado:")

    max_chars = 90
    for i in range(0, len(descripcion), max_chars):
        text.textLine(descripcion[i : i + max_chars])

    c.drawText(text)
    c.showPage()
    c.save()

    return nombre_archivo

   

@tickets_bp.route("/nuevo", methods=["GET", "POST"])
def nuevo_ticket():
    """Formulario para que el profesor reporte un problema."""
    if request.method == "POST":
        laboratorio = request.form.get("laboratorio", "").strip()
        codigo = request.form.get("codigo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        profesor = request.form.get("profesor", "").strip()
        if not profesor:
            profesor = "No especificado"

        if not laboratorio or not codigo or not descripcion:
            flash("Todos los campos son obligatorios (laboratorio, ID y problema).", "warning")
        else:
            conn = get_connection()
            cur = conn.cursor()
            fecha = datetime.now()
            estado = "Pendiente"
            prioridad = "Media"

            cur.execute(
                "INSERT INTO Tickets (Computadora_Codigo, Laboratorio, Descripcion, Profesor, Prioridad, Estado, Fecha) VALUES (?,?,?,?,?,?,?)",
                (codigo, laboratorio, descripcion, profesor, prioridad, estado, fecha),
            )
            conn.commit()

            # ID recién insertado
            cur.execute("SELECT @@IDENTITY")
            ticket_id = int(cur.fetchone()[0])

            conn.close()

            # PDF automático
            generar_pdf_ticket(ticket_id, laboratorio, codigo, descripcion)
            flash(f"Ticket #{ticket_id} creado y PDF generado correctamente.", "success")
            return redirect(url_for("tickets.lista_tickets"))

    return render_template("nuevo_ticket.html")


@tickets_bp.route("/", methods=["GET"])
def lista_tickets():


    if not session.get("autorizado"):
        return redirect(url_for("tickets.acceso"))

    conn = get_connection()
    cur = conn.cursor()

    filtro_lab = request.args.get("lab", "").strip()
    filtro_codigo = request.args.get("codigo", "").strip()
    filtro_estado = request.args.get("estado", "Todos").strip()

    query = "SELECT Id, Fecha, Laboratorio, Computadora_Codigo, Descripcion, Profesor, Prioridad, Estado FROM Tickets WHERE 1=1"
    params = []
    if filtro_lab:
        query += " AND Laboratorio LIKE ?"
        params.append(f"%{filtro_lab}%")
    if filtro_codigo:
        query += " AND Computadora_Codigo LIKE ?"
        params.append(f"%{filtro_codigo}%")
    if filtro_estado != "Todos":
        query += " AND Estado = ?"
        params.append(filtro_estado)

    query += " ORDER BY Fecha DESC"

    cur.execute(query, params)
    tickets = cur.fetchall()
    conn.close()

    return render_template(
        "tickets.html",
        tickets=tickets,
        filtro_lab=filtro_lab,
        filtro_codigo=filtro_codigo,
        filtro_estado=filtro_estado,
    )


@tickets_bp.route("/acceso", methods=["GET", "POST"])
def acceso():
    if request.method == "POST":
        password = request.form["password"]

        if password == "Administracion123":  
            session["autorizado"] = True
            return redirect(url_for("tickets.lista_tickets"))

        flash("Contraseña incorrecta", "danger")

    return render_template("tickets/acceso.html")




@tickets_bp.route("/editar/<int:ticket_id>", methods=["GET", "POST"])
def editar_ticket(ticket_id):
    """Editar un ticket existente (soporte puede cambiar estado, texto, etc.)."""
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        laboratorio = request.form.get("laboratorio", "").strip()
        codigo = request.form.get("codigo", "").strip()
        descripcion = request.form.get("descripcion", "").strip()
        profesor = request.form.get("profesor", "").strip()
        prioridad = request.form.get("prioridad", "").strip()
        estado = request.form.get("estado", "").strip()

        if not laboratorio or not codigo or not descripcion:
            flash("Laboratorio, ID y descripción son obligatorios.", "warning")
        else:
            cur.execute(
                """
                UPDATE Tickets
                SET Laboratorio = ?, Computadora_Codigo = ?, Descripcion = ?,
                    Profesor = ?, Prioridad = ?, Estado = ?
                WHERE Id = ?
                """,
                (laboratorio, codigo, descripcion, profesor, prioridad, estado, ticket_id),
            )
            conn.commit()
            conn.close()

            # regenerar PDF con info actualizada
            generar_pdf_ticket(ticket_id, laboratorio, codigo, descripcion)
            flash("Ticket actualizado correctamente.", "success")
            return redirect(url_for("tickets.lista_tickets"))

    # GET: cargar datos actuales
    cur.execute(
        "SELECT Id, Fecha, Laboratorio, Computadora_Codigo, Descripcion, Profesor, Prioridad, Estado FROM Tickets WHERE Id = ?",
        (ticket_id,),
    )
    ticket = cur.fetchone()
    conn.close()

    if not ticket:
        flash("El ticket indicado no existe.", "warning")
        return redirect(url_for("tickets.lista_tickets"))

    return render_template("editar_ticket.html", t=ticket)

@tickets_bp.route("/revision/<int:ticket_id>", methods=["POST"])
def marcar_revision(ticket_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE Tickets SET Estado = ? WHERE Id = ?",
        ("En revisión", ticket_id)
    )
    conn.commit()
    conn.close()

    flash(f"Ticket #{ticket_id} marcado como EN REVISIÓN.", "info")
    return redirect(url_for("tickets.lista_tickets"))


@tickets_bp.route("/eliminar/<int:ticket_id>", methods=["POST"])
def eliminar_ticket(ticket_id):
    """Eliminar definitivamente un ticket."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM Tickets WHERE Id = ?", (ticket_id,))
    conn.commit()
    conn.close()

    # Borrar PDF si existe
    nombre_archivo = f"ticket_{ticket_id}.pdf"
    ruta = os.path.join(PDF_FOLDER, nombre_archivo)
    if os.path.exists(ruta):
        os.remove(ruta)

    flash(f"El ticket #{ticket_id} fue eliminado correctamente.", "success")
    return redirect(url_for("tickets.lista_tickets"))

@tickets_bp.route("/solucionado/<int:ticket_id>", methods=["POST"])
def marcar_solucionado(ticket_id):
    conn = get_connection()
    cur = conn.cursor()
    nueva_fecha = datetime.now()
    cur.execute(
        "UPDATE Tickets SET Estado = ?, Fecha = ? WHERE Id = ?",
        ("Solucionado", nueva_fecha, ticket_id)
    )
    conn.commit()
    conn.close()
    flash(f"Ticket #{ticket_id} marcado como solucionado.", "success")
    return redirect(url_for("tickets.lista_tickets"))





    # borrar PDF si existe
    nombre_archivo = f"ticket_{ticket_id}.pdf"
    ruta = os.path.join(PDF_FOLDER, nombre_archivo)
    if os.path.exists(ruta):
        os.remove(ruta)

    flash("Ticket eliminado correctamente.", "success")
    return redirect(url_for("main.index"))





@tickets_bp.route("/pdf/<int:ticket_id>")
def descargar_pdf(ticket_id):
    nombre_archivo = f"ticket_{ticket_id}.pdf"
    ruta = os.path.join(PDF_FOLDER, nombre_archivo)
    if not os.path.exists(ruta):
        flash("El PDF de este ticket aún no existe.", "warning")
        return redirect(url_for("tickets.lista_tickets"))
    return send_from_directory(PDF_FOLDER, nombre_archivo, as_attachment=True)

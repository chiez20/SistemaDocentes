from flask import Blueprint, render_template, request, redirect, url_for, flash
from db.database import get_connection

computadoras_bp = Blueprint("computadoras", __name__)


@computadoras_bp.route("/", methods=["GET", "POST"])
def lista_computadoras():
    conn = get_connection()
    cur = conn.cursor()

    # CREAR NUEVA COMPUTADORA
    if request.method == "POST":
        laboratorio = request.form.get("laboratorio", "").strip()
        codigo = request.form.get("codigo", "").strip()
        componentes = request.form.get("componentes", "").strip()

        if not laboratorio or not codigo:
            flash("Laboratorio e ID de computadora son obligatorios.", "warning")
        else:
            try:
                cur.execute(
                    "INSERT INTO Computadoras (Codigo, Laboratorio, Componentes) VALUES (?,?,?)",
                    (codigo, laboratorio, componentes),
                )
                conn.commit()
                flash("Computadora registrada correctamente.", "success")
            except Exception:
                flash("Error: ya existe una computadora con ese ID o hubo un problema al guardar.", "danger")

    # FILTROS
    filtro_lab = request.args.get("lab", "").strip()
    filtro_codigo = request.args.get("codigo", "").strip()

    query = "SELECT Id, Laboratorio, Codigo, Componentes FROM Computadoras WHERE 1=1"
    params = []
    if filtro_lab:
        query += " AND Laboratorio LIKE ?"
        params.append(f"%{filtro_lab}%")
    if filtro_codigo:
        query += " AND Codigo LIKE ?"
        params.append(f"%{filtro_codigo}%")

    query += " ORDER BY Laboratorio, Codigo"

    cur.execute(query, params)
    computadoras = cur.fetchall()
    conn.close()

    return render_template(
        "computadoras.html",
        computadoras=computadoras,
        filtro_lab=filtro_lab,
        filtro_codigo=filtro_codigo,
    )


@computadoras_bp.route("/editar/<int:id_comp>", methods=["GET", "POST"])
def editar_computadora(id_comp):
    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":
        laboratorio = request.form.get("laboratorio", "").strip()
        codigo = request.form.get("codigo", "").strip()
        componentes = request.form.get("componentes", "").strip()

        if not laboratorio or not codigo:
            flash("Laboratorio e ID de computadora son obligatorios.", "warning")
        else:
            try:
                cur.execute(
                    "UPDATE Computadoras SET Laboratorio = ?, Codigo = ?, Componentes = ? WHERE Id = ?",
                    (laboratorio, codigo, componentes, id_comp),
                )
                conn.commit()
                flash("Computadora actualizada correctamente.", "success")
                conn.close()
                return redirect(url_for("computadoras.lista_computadoras"))
            except Exception:
                flash("Error al actualizar la computadora (ID duplicado u otro problema).", "danger")

    # Si es GET, cargar datos actuales
    cur.execute("SELECT Id, Laboratorio, Codigo, Componentes FROM Computadoras WHERE Id = ?", (id_comp,))
    comp = cur.fetchone()
    conn.close()

    if not comp:
        flash("La computadora indicada no existe.", "warning")
        return redirect(url_for("computadoras.lista_computadoras"))

    # comp[0]=Id, comp[1]=Lab, comp[2]=Codigo, comp[3]=Componentes
    return render_template("editar_computadora.html", comp=comp)


@computadoras_bp.route("/eliminar/<int:id_comp>", methods=["POST"])
def eliminar_computadora(id_comp):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM Computadoras WHERE Id = ?", (id_comp,))
    conn.commit()
    conn.close()
    flash("Computadora eliminada correctamente.", "success")
    return redirect(url_for("computadoras.lista_computadoras"))
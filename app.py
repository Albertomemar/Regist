# COMPILAR:    python app.py

import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, send_from_directory, session, url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

#====================================
#CONFIGURE APLICATION
#====================================
app = Flask(__name__)


@app.route("/rg_monogram_logo_green.png")
def rg_monogram_logo():
    return send_from_directory(app.root_path, "rg_monogram_logo_green.png")

# ============================================================
# Configure session
# ============================================================

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
app.config["DEMO"] = "RENDER" in os.environ  # public demo: show the demo users on the login page
Session(app)


# ============================================================
# Configure database
# ============================================================

db = SQL("sqlite:///datos.db")


def redirect_to_agenda(puesto):
    agenda_endpoints = {
        "saler": "agendasaler",
        "administrative": "agendaadministrative",
        "coordinator": "agendacoordinator",
    }
    endpoint = agenda_endpoints.get(puesto)

    if endpoint is None:
        return render_template("error.html", message="That job position has no agenda yet")

    return redirect(url_for(endpoint))




# ============================================================
# Register
# ============================================================
@app.route("/", methods=["GET", "POST"])
def register():

    # SI BOTON REGISTRAR
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirm = request.form.get("confirm-password")
        puesto = request.form.get("puesto")
        bussiness = request.form.get("bussiness")
        bussiness_password = request.form.get("bussiness_password")

        # NO RELLENA
        if not username or not password or not confirm or not puesto or not bussiness or not bussiness_password:
            return render_template("error.html", message="You have to register")

        #CHECKEAR SI EXISTE USUARIO
        others = db.execute("SELECT username FROM users WHERE bussiness = ? AND username = ?", bussiness, username)
        if len(others) > 0:
            return render_template("error.html", message="That user exists already")

        # SI LA CONTRASEÑA NO COINCIDE
        if password != confirm:
            return render_template("error.html", message="Passwords don't match")

        regist = db.execute("SELECT * FROM users WHERE bussiness = ?", bussiness)
        if not regist:
            return render_template("error.html", message="That bussiness don't exists yet, if you want to create it go to regist bussiness")

        thepassword = db.execute(
            "SELECT bussiness_password FROM users WHERE bussiness = ? AND bussiness_password IS NOT NULL LIMIT 1",
            bussiness
        )
        if not thepassword or not check_password_hash(thepassword[0]["bussiness_password"], bussiness_password):
            return render_template("error.html", message="The password of the bussiness is not correct")

        # GUARDAR EN DATOS
        hash = generate_password_hash(password)
        db.execute("INSERT INTO users (username, hash, puesto, bussiness) VALUES (?, ?, ?, ?)", username, hash, puesto, bussiness)
        user = db.execute("SELECT id FROM users WHERE username = ? AND bussiness = ? ORDER BY id DESC LIMIT 1", username, bussiness)

        #GUARDAR SESION
        session["id"] = user[0]["id"]
        session["username"] = username
        session["puesto"] = puesto
        session["bussiness"] = bussiness

        return redirect_to_agenda(puesto)


    return render_template("register.html")


# ============================================================
# Bussiness
# ============================================================
@app.route("/bussiness", methods=["GET", "POST"])
def bussiness():
    if request.method == "POST":
        bussiness = request.form.get("bussiness")
        password = request.form.get("password")
        confirm = request.form.get("confirm")
        if not bussiness or not password or not confirm:
            return render_template("error.html", message="Complete with the bussines and the password")
        if password != confirm:
            return render_template("error.html", message="The password and the confirm are not the same")

        existing = db.execute("SELECT bussiness FROM users WHERE bussiness = ?", bussiness)
        existing_bussiness = db.execute("SELECT id FROM bussiness WHERE bussiness = ?", bussiness)
        if existing or existing_bussiness:
            return render_template("error.html", message="That bussiness already exists")

        hash_bussiness = generate_password_hash(password)
        db.execute("INSERT INTO users (bussiness, bussiness_password) VALUES (?, ?)", bussiness, hash_bussiness)
        db.execute(
            "INSERT INTO bussiness (bussiness, bussiness_password) VALUES (?, ?)",
            bussiness, hash_bussiness,
        )
        return redirect(url_for("register"))

    return render_template("bussiness.html")




# ============================================================
# Login
# ============================================================
@app.route("/login", methods=["GET", "POST"])
def login():
    # SI BOTON REGISTRAR
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        puesto = request.form.get("puesto")
        bussiness = request.form.get("bussiness")
        bussiness_password = request.form.get("bussiness_password")

        # SI NO RELLA
        if not username or not password or not puesto or not bussiness or not bussiness_password:
            return render_template("error.html", message="You have to log in")

        # COMPROBAR SI USUARIO EXISTE
        user = db.execute("SELECT * FROM users WHERE username = ? AND bussiness = ?", username, bussiness)
        if not user:
            return render_template("error.html", message="That username don't exists")

        # COMPROBAR CONTRASEÑA
        if not check_password_hash(user[0]["hash"], password):
            return render_template("error.html", message="The password is not correct")

        business = db.execute(
            "SELECT bussiness_password FROM users WHERE bussiness = ? AND bussiness_password IS NOT NULL LIMIT 1",
            bussiness
        )
        if not business or not check_password_hash(business[0]["bussiness_password"], bussiness_password):
            return render_template("error.html", message="The password of the bussiness is not correct")

        # COMPROBAR QUE EL PUESTO ES EL GUARDADO EN LA BASE DE DATOS
        if puesto != user[0]["puesto"]:
            return render_template("error.html", message="The job position is not correct")

        # GUARDAR SESION
        session["id"] = user[0]["id"]
        session["username"] = username
        session["puesto"] = puesto
        session["bussiness"] = bussiness

        return redirect_to_agenda(puesto)

    return render_template("login.html")

# ============================================================
# Information
# ============================================================
@app.route("/information", methods=["GET"])
def information():
    return render_template("information.html")

# ============================================================
# Logout
# ============================================================
@app.route("/logout")
def logout():
    session.clear()
    return render_template("login.html")

# ============================================================
# Perfil
# ============================================================
@app.route("/perfil", methods=["GET", "POST"])
def perfil():

    # LOGOUT
    if "id" not in session:
        return render_template("login.html")

    # POST
    if request.method == "POST":
        username = request.form.get("username")
        bussiness = request.form.get("bussiness")
        puesto = request.form.get("puesto")
        password = request.form.get("password")
        confirm = request.form.get("confirm")

        # COMPROBAR VARIABLES
        if not username or not bussiness or not puesto:
            return render_template("error.html", message="You have to put your username, your bussiness and your job position, whether or not you want to change your details")

        db.execute("UPDATE users SET username = ?, bussiness = ?, puesto = ? WHERE id = ?", username, bussiness, puesto, session["id"])
        # CONTRASEÑA
        if password and confirm:
            if password != confirm:
                return render_template("error.html", message="Your new password and the confirm password are not the same")
            hash = generate_password_hash(password)
            db.execute("UPDATE users SET hash = ? WHERE username = ?", hash, username)
        if password and not confirm:
            return render_template("error.html", message="Confirm the password")
        if confirm and not password:
            return render_template("error.html", message="Put the password")

        session["username"] = username
        session["puesto"] = puesto
        session["bussiness"] = bussiness
        return redirect_to_agenda(puesto)

    return render_template("perfil.html", username=session["username"], puesto=session["puesto"], bussiness=session["bussiness"])



# ============================================================
# Agenda Saler
# ============================================================
@app.route("/agendasaler", methods=["GET", "POST"])
def agendasaler():
    if "id" not in session:
        return redirect("/login")

    if request.method == "POST":
        day = request.form.get("day")
        note = request.form.get("note")
        notifications = request.form.get("notification")
        username = session["username"]
        puesto = session["puesto"]
        bussiness = session["bussiness"]

        if day == "Monday":
            lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Monday", bussiness)

            if len(lunes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?", note, notifications, username, "Monday", bussiness)

            else:
                db.execute("INSERT INTO notes (weekday, notes, notifications, username, puesto, bussiness) VALUES (?, ?, ?, ?, ?, ?)", "Monday", note, notifications, username, puesto, bussiness)


        elif day == "Tuesday":
            martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Tuesday", bussiness)

            if len(martes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                   note, notifications, username, "Tuesday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Tuesday")


        elif day == "Wednesday":
            miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Wednesday", bussiness)
            if len(miercoles) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Wednesday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Wednesday")


        elif day == "Thursday":
            jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Thursday", bussiness)

            if len(jueves) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Thursday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Thursday")


        elif day == "Friday":
            viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Friday", bussiness)
            if len(viernes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Friday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Friday")


        elif day == "Saturday":
            sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Saturday")

            if len(sabado) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Saturday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Saturday")


        elif day == "Sunday":
            domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Sunday", bussiness)

            if len(domingo) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Sunday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Sunday")

            lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Monday", bussiness)
            martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Tuesday", bussiness)
            miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Wednesday", bussiness)
            jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Thursday", bussiness)
            viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Friday", bussiness)
            sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Saturday", bussiness)
            domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Sunday", bussiness)

            notelunes = lunes[0]["notes"] if len(lunes) > 0 else None
            notemartes = martes[0]["notes"] if len(martes) > 0 else None
            notemiercoles = miercoles[0]["notes"] if len(miercoles) > 0 else None
            notejueves = jueves[0]["notes"] if len(jueves) > 0 else None
            noteviernes = viernes[0]["notes"] if len(viernes) > 0 else None
            notesabado = sabado[0]["notes"] if len(sabado) > 0 else None
            notedomingo = domingo[0]["notes"] if len(domingo) > 0 else None

            notificacionlunes = lunes[0]["notifications"] if len(lunes) > 0 else None
            notificacionmartes = martes[0]["notifications"] if len(martes) > 0 else None
            notificacionmiercoles = miercoles[0]["notifications"] if len(miercoles) > 0 else None
            notificacionjueves = jueves[0]["notifications"] if len(jueves) > 0 else None
            notificacionviernes = viernes[0]["notifications"] if len(viernes) > 0 else None
            notificacionsabado = sabado[0]["notifications"] if len(sabado) > 0 else None
            notificaciondomingo = domingo[0]["notifications"] if len(domingo) > 0 else None

            return render_template("saler-agenda.html", username=session["username"],
            puesto=session["puesto"],
            notelunes=notelunes,
            notemartes=notemartes,
            notemiercoles=notemiercoles,
            notejueves=notejueves,
            noteviernes=noteviernes,
            notesabado=notesabado,
            notedomingo=notedomingo,
            notificacionlunes=notificacionlunes,
            notificacionmartes=notificacionmartes,
            notificacionmiercoles=notificacionmiercoles,
            notificacionjueves=notificacionjueves,
            notificacionviernes=notificacionviernes,
            notificacionsabado=notificacionsabado,
            notificaciondomingo=notificaciondomingo)

        # RESET
        if request.form.get("reset"):
            db.execute("DELETE FROM notes WHERE username = ? AND bussiness = ?", username, bussiness)
            return render_template("saler-agenda.html", username=session["username"])




    lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Monday", session["bussiness"])
    martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Tuesday", session["bussiness"])
    miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Wednesday", session["bussiness"])
    jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Thursday", session["bussiness"])
    viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Friday", session["bussiness"])
    sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Saturday", session["bussiness"])
    domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Sunday", session["bussiness"])

    return render_template("saler-agenda.html",
        username=session["username"],
        puesto=session["puesto"],
        notelunes=lunes[0]["notes"] if len(lunes) > 0 else None,
        notemartes=martes[0]["notes"] if len(martes) > 0 else None,
        notemiercoles=miercoles[0]["notes"] if len(miercoles) > 0 else None,
        notejueves=jueves[0]["notes"] if len(jueves) > 0 else None,
        noteviernes=viernes[0]["notes"] if len(viernes) > 0 else None,
        notesabado=sabado[0]["notes"] if len(sabado) > 0 else None,
        notedomingo=domingo[0]["notes"] if len(domingo) > 0 else None,
        notificacionlunes=lunes[0]["notifications"] if len(lunes) > 0 else None,
        notificacionmartes=martes[0]["notifications"] if len(martes) > 0 else None,
        notificacionmiercoles=miercoles[0]["notifications"] if len(miercoles) > 0 else None,
        notificacionjueves=jueves[0]["notifications"] if len(jueves) > 0 else None,
        notificacionviernes=viernes[0]["notifications"] if len(viernes) > 0 else None,
        notificacionsabado=sabado[0]["notifications"] if len(sabado) > 0 else None,
        notificaciondomingo=domingo[0]["notifications"] if len(domingo) > 0 else None
    )


# ============================================================
# Meeting SALER
# ============================================================
@app.route("/meetings", methods=["GET", "POST"])
@app.route("/meeting-saler", methods=["GET", "POST"])
def meetings():
    # SIN SESION
    if "id" not in session:
        return redirect("/login")

    bussiness = session["bussiness"]
    
    # SI SE CREA NUEVA REUNION
    if request.method == "POST" and request.form.get("action") == "new":
        day = request.form.get("day")
        hour = request.form.get("hour")
        affair = request.form.get("affair")
        location = request.form.get("location")
        organizer = request.form.get("organizer")

        if not day or not hour or not affair or not location or not organizer:
            return render_template("error.html", message="Complete all the meeting details")

        db.execute(
            """
            INSERT INTO meetings
            (bussiness, day, hour, affair, location, status, organizer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            bussiness, day, hour, affair, location, "upcoming", organizer
        )
        
        
    # SI SE CAMBIA EL ESTADO DE LA REUNION
    elif request.method == "POST" and request.form.get("action") == "update":
        meeting_id = request.form.get("meeting_id")
        status = request.form.get("status")
        decisions = request.form.get("decisions", "")

        if not meeting_id or status not in ("upcoming", "completed", "cancelled"):
            return render_template("error.html", message="Invalid meeting update")
        
        # COMPLETADO
        if status == "completed":
            if not decisions or not decisions.strip():
                return render_template("error.html", message="Add the meeting decisions before marking it as completed")
            db.execute(
                "UPDATE meetings SET status = ?, decisions = ? WHERE id = ? AND bussiness = ?",
                status, decisions, meeting_id, bussiness)
            
        # CANCELADO
        elif status == "cancelled":
            db.execute("DELETE FROM meetings WHERE rowid = ? AND bussiness = ?", meeting_id, bussiness)
            
        # UPCOMING
        else:
            db.execute(
                "UPDATE meetings SET status = ? WHERE id = ? AND bussiness = ?",
                status, meeting_id, bussiness
            )
            
    # RECARGAR PAGINA
    return redirect(url_for("meetings")) if request.method == "POST" else render_template(
        "meetings.html",
        username=session["username"],
        puesto=session["puesto"],
        upcoming_meetings=db.execute(
            "SELECT * FROM meetings WHERE bussiness = ? AND status = ? ORDER BY day, hour",
            bussiness, "upcoming"
        ),
        completed_meetings=db.execute(
            "SELECT * FROM meetings WHERE bussiness = ? AND status = ? ORDER BY day DESC, hour DESC",
            bussiness, "completed"
        )
    )


# ============================================================
# Sales SALER
# ============================================================
@app.route("/sales", methods=["GET", "POST"])
def sales():
    # SIN SESION
    if "id" not in session:
        return redirect("/login")
    
    username = session["username"]
    bussiness = session["bussiness"]
    
    if request.method == "POST" and request.form.get("action") == "new":
        customer = request.form.get("customer")
        affair = request.form.get("affair")
        day = request.form.get("day")
        hour = request.form.get("hour")
        location = request.form.get("location")
        status = request.form.get("status")
        price = request.form.get("price")
        
        if not status:
            return render_template("error.html", message="You have to regist the sale")
        
        if status == "upcoming":
            if not customer or not affair or not day or not hour or not location:
                return render_template("error.html", message="You have to regist the sale")
            db.execute("INSERT INTO sales (username, bussiness, customer, affair, day, hour, location, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", username, bussiness, customer, affair, day, hour, location, status)
            
        elif status == "completed":
            if not customer or not affair or not price:
                return render_template("error.html", message="You have to regist the sale")
            db.execute("INSERT INTO sales (username, bussiness, customer, affair, status, price) VALUES (?, ?, ?, ?, ?, ?)", username, bussiness, customer, affair, status, price)
            
    elif request.method == "POST" and request.form.get("action") == "update":
        customer = request.form.get("customer")
        affair = request.form.get("affair")
        day = request.form.get("day")
        hour = request.form.get("hour")
        location = request.form.get("location")
        status = request.form.get("status")
        price = request.form.get("price")
        sales_id = request.form.get("sales_id")
        
        if status == "upcoming":
            if not day or not hour:
                return render_template("error.html", message="You have to regist the sale")
            db.execute("UPDATE sales SET status = ?, day = ?, hour = ? WHERE username = ? AND bussiness = ? AND id = ?", status, day, hour, username, bussiness, sales_id)
                
        elif status == "completed":
            if not price:
                return render_template("error.html", message="You have to regist the price of the sale")
            db.execute("UPDATE sales SET status = ?, price = ? WHERE username = ? AND bussiness = ? AND id = ?", status, price, username, bussiness, sales_id)
            
        elif status == "cancelled":
            db.execute("DELETE FROM sales WHERE username = ? AND bussiness = ? AND id = ?", username, bussiness, sales_id)

        # RECARGAR PAGINA
    return redirect(url_for("sales")) if request.method == "POST" else render_template(
        "sales.html",
        username=session["username"],
        puesto=session["puesto"],
        upcoming_sale=db.execute(
            "SELECT * FROM sales WHERE bussiness = ? AND status = ? AND username = ? ORDER BY day, hour",
            bussiness, "upcoming", username
        ),
        completed_sales=db.execute(
            "SELECT * FROM sales WHERE bussiness = ? AND status = ? AND username = ? ORDER BY day DESC, hour DESC",
            bussiness, "completed", username
        )
    )


# ============================================================
# Agenda Administrative
# ============================================================
@app.route("/agendaadministrative", methods=["GET", "POST"])
def agendaadministrative():
    if "id" not in session:
        return redirect("/login")

    if request.method == "POST":
        day = request.form.get("day")
        note = request.form.get("note")
        notifications = request.form.get("notification")
        username = session["username"]
        puesto = session["puesto"]
        bussiness = session["bussiness"]

        if day == "Monday":
            lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Monday", bussiness)

            if len(lunes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?", note, notifications, username, "Monday", bussiness)

            else:
                db.execute("INSERT INTO notes (weekday, notes, notifications, username, puesto, bussiness) VALUES (?, ?, ?, ?, ?, ?)", "Monday", note, notifications, username, puesto, bussiness)


        elif day == "Tuesday":
            martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Tuesday", bussiness)

            if len(martes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                   note, notifications, username, "Tuesday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Tuesday")


        elif day == "Wednesday":
            miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Wednesday", bussiness)
            if len(miercoles) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Wednesday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Wednesday")


        elif day == "Thursday":
            jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Thursday", bussiness)

            if len(jueves) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Thursday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Thursday")


        elif day == "Friday":
            viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Friday", bussiness)
            if len(viernes) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Friday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Friday")


        elif day == "Saturday":
            sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Saturday")

            if len(sabado) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Saturday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Saturday")


        elif day == "Sunday":
            domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Sunday", bussiness)

            if len(domingo) > 0:
                db.execute("UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                                   note, notifications, username, "Sunday", bussiness)
            else:
                db.execute("INSERT INTO notes (notes, notifications, username, puesto, bussiness, weekday) VALUES (?, ?, ?, ?, ?, ?)",
                   note, notifications, username, puesto, bussiness, "Sunday")

            lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Monday", bussiness)
            martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Tuesday", bussiness)
            miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Wednesday", bussiness)
            jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Thursday", bussiness)
            viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Friday", bussiness)
            sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Saturday", bussiness)
            domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", username, "Sunday", bussiness)

            notelunes = lunes[0]["notes"] if len(lunes) > 0 else None
            notemartes = martes[0]["notes"] if len(martes) > 0 else None
            notemiercoles = miercoles[0]["notes"] if len(miercoles) > 0 else None
            notejueves = jueves[0]["notes"] if len(jueves) > 0 else None
            noteviernes = viernes[0]["notes"] if len(viernes) > 0 else None
            notesabado = sabado[0]["notes"] if len(sabado) > 0 else None
            notedomingo = domingo[0]["notes"] if len(domingo) > 0 else None

            notificacionlunes = lunes[0]["notifications"] if len(lunes) > 0 else None
            notificacionmartes = martes[0]["notifications"] if len(martes) > 0 else None
            notificacionmiercoles = miercoles[0]["notifications"] if len(miercoles) > 0 else None
            notificacionjueves = jueves[0]["notifications"] if len(jueves) > 0 else None
            notificacionviernes = viernes[0]["notifications"] if len(viernes) > 0 else None
            notificacionsabado = sabado[0]["notifications"] if len(sabado) > 0 else None
            notificaciondomingo = domingo[0]["notifications"] if len(domingo) > 0 else None

            return render_template("administrative-agenda.html", username=session["username"],
            puesto=session["puesto"],
            notelunes=notelunes,
            notemartes=notemartes,
            notemiercoles=notemiercoles,
            notejueves=notejueves,
            noteviernes=noteviernes,
            notesabado=notesabado,
            notedomingo=notedomingo,
            notificacionlunes=notificacionlunes,
            notificacionmartes=notificacionmartes,
            notificacionmiercoles=notificacionmiercoles,
            notificacionjueves=notificacionjueves,
            notificacionviernes=notificacionviernes,
            notificacionsabado=notificacionsabado,
            notificaciondomingo=notificaciondomingo)

        # RESET
        if request.form.get("reset"):
            db.execute("DELETE FROM notes WHERE username = ? AND bussiness = ?", username, bussiness)
            return render_template("administrative-agenda.html", username=session["username"])




    lunes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Monday", session["bussiness"])
    martes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Tuesday", session["bussiness"])
    miercoles = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Wednesday", session["bussiness"])
    jueves = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Thursday", session["bussiness"])
    viernes = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Friday", session["bussiness"])
    sabado = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Saturday", session["bussiness"])
    domingo = db.execute("SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?", session["username"], "Sunday", session["bussiness"])

    return render_template("administrative-agenda.html",
        username=session["username"],
        puesto=session["puesto"],
        notelunes=lunes[0]["notes"] if len(lunes) > 0 else None,
        notemartes=martes[0]["notes"] if len(martes) > 0 else None,
        notemiercoles=miercoles[0]["notes"] if len(miercoles) > 0 else None,
        notejueves=jueves[0]["notes"] if len(jueves) > 0 else None,
        noteviernes=viernes[0]["notes"] if len(viernes) > 0 else None,
        notesabado=sabado[0]["notes"] if len(sabado) > 0 else None,
        notedomingo=domingo[0]["notes"] if len(domingo) > 0 else None,
        notificacionlunes=lunes[0]["notifications"] if len(lunes) > 0 else None,
        notificacionmartes=martes[0]["notifications"] if len(martes) > 0 else None,
        notificacionmiercoles=miercoles[0]["notifications"] if len(miercoles) > 0 else None,
        notificacionjueves=jueves[0]["notifications"] if len(jueves) > 0 else None,
        notificacionviernes=viernes[0]["notifications"] if len(viernes) > 0 else None,
        notificacionsabado=sabado[0]["notifications"] if len(sabado) > 0 else None,
        notificaciondomingo=domingo[0]["notifications"] if len(domingo) > 0 else None
    )

# ============================================================
# Agenda Coordinator
# ============================================================
@app.route("/agendacoordinator", methods=["GET", "POST"])
def agendacoordinator():
    if "id" not in session:
        return redirect("/login")

    if session.get("puesto") != "coordinator":
        return render_template("error.html", message="This agenda is only available to coordinators")

    username = session["username"]
    puesto = session["puesto"]
    bussiness = session["bussiness"]
    weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

    if request.method == "POST":
        if request.form.get("reset"):
            db.execute("DELETE FROM notes WHERE username = ? AND bussiness = ?", username, bussiness)
            return redirect(url_for("agendacoordinator"))

        day = request.form.get("day")
        note = request.form.get("note")
        notifications = request.form.get("notification")
        if day not in weekdays:
            return render_template("error.html", message="Choose a valid weekday")

        saved_note = db.execute(
            "SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?",
            username, day, bussiness,
        )
        if saved_note:
            db.execute(
                "UPDATE notes SET notes = ?, notifications = ? WHERE username = ? AND weekday = ? AND bussiness = ?",
                note, notifications, username, day, bussiness,
            )
        else:
            db.execute(
                "INSERT INTO notes (weekday, notes, notifications, username, puesto, bussiness) VALUES (?, ?, ?, ?, ?, ?)",
                day, note, notifications, username, puesto, bussiness,
            )
        return redirect(url_for("agendacoordinator"))

    notes_by_day = {
        day: db.execute(
            "SELECT * FROM notes WHERE username = ? AND weekday = ? AND bussiness = ?",
            username, day, bussiness,
        )
        for day in weekdays
    }

    return render_template(
        "coordinator-agenda.html",
        username=username,
        puesto=puesto,
        notelunes=notes_by_day["Monday"][0]["notes"] if notes_by_day["Monday"] else None,
        notemartes=notes_by_day["Tuesday"][0]["notes"] if notes_by_day["Tuesday"] else None,
        notemiercoles=notes_by_day["Wednesday"][0]["notes"] if notes_by_day["Wednesday"] else None,
        notejueves=notes_by_day["Thursday"][0]["notes"] if notes_by_day["Thursday"] else None,
        noteviernes=notes_by_day["Friday"][0]["notes"] if notes_by_day["Friday"] else None,
        notesabado=notes_by_day["Saturday"][0]["notes"] if notes_by_day["Saturday"] else None,
        notedomingo=notes_by_day["Sunday"][0]["notes"] if notes_by_day["Sunday"] else None,
        notificacionlunes=notes_by_day["Monday"][0]["notifications"] if notes_by_day["Monday"] else None,
        notificacionmartes=notes_by_day["Tuesday"][0]["notifications"] if notes_by_day["Tuesday"] else None,
        notificacionmiercoles=notes_by_day["Wednesday"][0]["notifications"] if notes_by_day["Wednesday"] else None,
        notificacionjueves=notes_by_day["Thursday"][0]["notifications"] if notes_by_day["Thursday"] else None,
        notificacionviernes=notes_by_day["Friday"][0]["notifications"] if notes_by_day["Friday"] else None,
        notificacionsabado=notes_by_day["Saturday"][0]["notifications"] if notes_by_day["Saturday"] else None,
        notificaciondomingo=notes_by_day["Sunday"][0]["notifications"] if notes_by_day["Sunday"] else None,
    )


# ============================================================
# Contability
# ============================================================
@app.route("/contability", methods=["GET", "POST"])
def contability():
    if "id" not in session:
        return redirect("/login")

    bussiness = session["bussiness"]

    if request.method == "POST":
        action = request.form.get("action")
        year = request.form.get("year")

        if not year:
            return render_template("error.html", message="Put the year of the entrys page")

        if action == "add":
            db.execute("INSERT INTO entrys (bussiness, year) VALUES (?, ?)", bussiness, year)
        elif action == "delete":
            db.execute("DELETE FROM entrys WHERE bussiness = ? AND year = ?", bussiness, year)

        return redirect(url_for("contability"))

    return render_template(
        "contability.html",
        username=session["username"],
        puesto=session["puesto"],
        entrys_pages=db.execute(
            "SELECT year FROM entrys WHERE bussiness = ? ORDER BY year DESC",
            bussiness
        )
    )

# ============================================================
# Contability Entrys
# ============================================================
@app.route("/contabilityentrys/<int:year>", methods=["GET", "POST"])
def contabilityentrys(year):
    if "id" not in session:
        return redirect("/login")

    bussiness = session["bussiness"]
    accounting_page = db.execute(
        "SELECT year FROM entrys WHERE bussiness = ? AND year = ?",
        bussiness,
        year
    )
    if not accounting_page:
        return render_template("error.html", message="That accounting year does not exist")

    if request.method == "POST":
        action = request.form.get("action")

        if action == "new":
            date = request.form.get("date")
            description = request.form.get("description")
            debit_account = request.form.get("debit_account")
            credit_account = request.form.get("credit_account")
            debit_amount = request.form.get("debit_amount")
            credit_amount = request.form.get("credit_amount")
            if not all((date, description, debit_account, credit_account, debit_amount, credit_amount)):
                return render_template("error.html", message="You have to complete the data of the entry")

            last_number = db.execute(
                "SELECT MAX(number) AS max_number FROM contability WHERE year = ? AND bussiness = ?",
                year,
                bussiness
            )[0]["max_number"]
            next_number = (last_number or 0) + 1
            db.execute(
                "INSERT INTO contability (year, number, bussiness, date, description, debit_account, credit_account, debit_amount, credit_amount) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                year, next_number, bussiness, date, description, debit_account,
                credit_account, debit_amount, credit_amount
            )

        elif action == "edit":
            number = request.form.get("number")
            date = request.form.get("date")
            description = request.form.get("description")
            debit_account = request.form.get("debit_account")
            credit_account = request.form.get("credit_account")
            debit_amount = request.form.get("debit_amount")
            credit_amount = request.form.get("credit_amount")
            if not number or not all((date, description, debit_account, credit_account, debit_amount, credit_amount)):
                return render_template("error.html", message="You have to complete the data of the entry")
            db.execute(
                "UPDATE contability SET date = ?, description = ?, debit_account = ?, credit_account = ?, debit_amount = ?, credit_amount = ? "
                "WHERE year = ? AND bussiness = ? AND number = ?",
                date, description, debit_account, credit_account, debit_amount,
                credit_amount, year, bussiness, number
            )

        elif action == "delete":
            number = request.form.get("number")
            if not number:
                return render_template("error.html", message="Select an entry to delete")
            db.execute(
                "DELETE FROM contability WHERE bussiness = ? AND number = ? AND year = ?",
                bussiness,
                number,
                year
            )

        return redirect(url_for("contabilityentrys", year=year))

    return render_template(
        "contabilityentrys.html",
        username=session["username"],
        puesto=session["puesto"],
        year=year,
        entrys=db.execute(
            "SELECT * FROM contability WHERE bussiness = ? AND year = ? ORDER BY number",
            bussiness, year
        ),
    )


# ============================================================
# Warehouse Index
# ============================================================
@app.route("/warehouse", methods=["GET", "POST"])
def warehouse():
    if "id" not in session:
        return redirect("/login")

    bussiness = session["bussiness"]

    if request.method == "POST":
        action = request.form.get("action")
        name = request.form.get("name")
        code = request.form.get("code")

        if not name or not code:
            return render_template("error.html", message="Put or select the name and the code")

        if action == "add":
            existing_product = db.execute(
                "SELECT name FROM warehouse WHERE bussiness = ? AND name = ? AND code = ?",
                bussiness,
                name,
                code
            )
            if existing_product:
                return render_template("error.html", message="That product already exists")
            db.execute("INSERT INTO warehouse (bussiness, name, code) VALUES (?, ?, ?)", bussiness, name, code)
        elif action == "delete":
            db.execute("DELETE FROM products WHERE bussiness = ? AND name = ? AND code = ?", bussiness, name, code)
            db.execute("DELETE FROM warehouse WHERE bussiness = ? AND name = ? AND code = ?", bussiness, name, code)

        return redirect(url_for("warehouse"))

    return render_template(
        "warehouse.html",
        username=session["username"],
        puesto=session["puesto"],
        warehouse_products=db.execute(
            "SELECT * FROM warehouse WHERE bussiness = ?",
            bussiness
        )
    )


def recalculate_product_stock(bussiness, name, code):
    stock = 0.0
    operations = db.execute(
        "SELECT id, quantity, type FROM products WHERE bussiness = ? AND name = ? AND code = ? ORDER BY id",
        bussiness,
        name,
        code
    )

    for operation in operations:
        quantity = float(operation["quantity"])
        if operation["type"] == "in":
            stock += quantity
        elif operation["type"] == "out":
            stock -= quantity

        displayed_stock = int(stock) if stock.is_integer() else stock
        db.execute(
            "UPDATE products SET stock = ? WHERE id = ? AND bussiness = ? AND name = ? AND code = ?",
            displayed_stock,
            operation["id"],
            bussiness,
            name,
            code
        )



# ============================================================
# Warehouse product
# ============================================================
@app.route("/product/<name>/<code>", methods=["GET", "POST"])
def product(name, code):
    if "id" not in session:
        return redirect("/login")

    bussiness = session["bussiness"]
    product_page = db.execute(
        "SELECT name, code FROM warehouse WHERE bussiness = ? AND code = ? AND name = ?",
        bussiness,
        code, name
    )
    if not product_page:
        return render_template("error.html", message="That product does not exist")

    if request.method == "POST":
        action = request.form.get("action")
        if action == "new":
            date = request.form.get("date")
            quantity = request.form.get("quantity")
            movement_type = request.form.get("type")
            invoice = request.form.get("invoice")
            unit_cost = request.form.get("unit_cost")
            total_cost = request.form.get("total_cost")

            if not all((date, quantity, movement_type, invoice, unit_cost, total_cost)) or movement_type not in ("in", "out"):
                return render_template("error.html", message="Complete the information correctly")
            try:
                if float(quantity) < 0:
                    raise ValueError
            except ValueError:
                return render_template("error.html", message="Quantity must be a non-negative number")

            db.execute(
                "INSERT INTO products (bussiness, name, code, date, quantity, type, invoice, unit_cost, total_cost, stock) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                bussiness, name, code, date, quantity, movement_type, invoice, unit_cost, total_cost, 0
            )
            recalculate_product_stock(bussiness, name, code)

        elif action == "edit":
            operation_id = request.form.get("id")
            date = request.form.get("date")
            quantity = request.form.get("quantity")
            movement_type = request.form.get("type")
            invoice = request.form.get("invoice")
            unit_cost = request.form.get("unit_cost")
            total_cost = request.form.get("total_cost")
            if not operation_id or not all((date, quantity, movement_type, invoice, unit_cost, total_cost)) or movement_type not in ("in", "out"):
                return render_template("error.html", message="Complete the information correctly")
            try:
                if float(quantity) < 0:
                    raise ValueError
            except ValueError:
                return render_template("error.html", message="Quantity must be a non-negative number")

            db.execute(
                "UPDATE products SET date = ?, quantity = ?, type = ?, invoice = ?, unit_cost = ?, total_cost = ? "
                "WHERE bussiness = ? AND name = ? AND code = ? AND id = ?",
                date, quantity, movement_type, invoice, unit_cost, total_cost,
                bussiness, name, code, operation_id
            )
            recalculate_product_stock(bussiness, name, code)

        elif action == "delete":
            operation_id = request.form.get("id")
            if not operation_id:
                return render_template("error.html", message="Select an operation to delete")
            db.execute(
                "DELETE FROM products WHERE bussiness = ? AND name = ? AND code = ? AND id = ?",
                bussiness, name, code, operation_id
            )
            recalculate_product_stock(bussiness, name, code)

        return redirect(url_for("product", name=name, code=code))

    return render_template(
        "product.html",
        username=session["username"],
        puesto=session["puesto"],
        name=name,
        code=code,
        operations=db.execute(
            "SELECT * FROM products WHERE bussiness = ? AND name = ? AND code = ? ORDER BY id",
            bussiness, name, code
        ),
    )



# ============================================================
# Bussiness consult
# ============================================================
@app.route("/bussiness-consult", methods=["GET", "POST"])
def bussinessconsult():
    if "id" not in session:
        return redirect("/login")
    if session.get("puesto") != "coordinator":
        return render_template("error.html", message="This page is only available to coordinators")

    current_bussiness = session["bussiness"]
    business = db.execute("SELECT * FROM bussiness WHERE bussiness = ?", current_bussiness)
    if not business:
        return render_template("error.html", message="This bussiness has no registered company profile")
    business = business[0]

    if request.method == "POST":
        new_bussiness = request.form.get("bussiness", "").strip()
        service = request.form.get("service", "").strip()
        legal_name = request.form.get("legal_name", "").strip()
        email = request.form.get("email", "").strip()
        website = request.form.get("website", "").strip()
        current_password = request.form.get("current_bussiness_password")
        new_password = request.form.get("bussiness_password")
        confirm_password = request.form.get("confirm_password")

        if not all((new_bussiness, service, legal_name, email, website, current_password)):
            return render_template("error.html", message="Complete all company details and the current password")
        if not verify_bussiness_password(current_bussiness, current_password):
            return render_template("error.html", message="The password of the bussiness is not correct")
        if new_password or confirm_password:
            if not new_password or new_password != confirm_password:
                return render_template("error.html", message="The new business passwords do not match")
            updated_password = generate_password_hash(new_password)
        else:
            updated_password = business["bussiness_password"]

        duplicate = db.execute(
            "SELECT id FROM bussiness WHERE bussiness = ? AND id != ?",
            new_bussiness, business["id"],
        )
        if duplicate:
            return render_template("error.html", message="That bussiness already exists")

        db.execute(
            "UPDATE bussiness SET bussiness = ?, bussiness_password = ?, service = ?, legal_name = ?, email = ?, website = ? WHERE id = ?",
            new_bussiness, updated_password, service, legal_name, email, website, business["id"],
        )
        for table in ("users", "notes", "meetings", "sales", "entrys", "contability", "warehouse", "products"):
            if table == "users":
                db.execute(
                    "UPDATE users SET bussiness = ?, bussiness_password = ? WHERE bussiness = ?",
                    new_bussiness, updated_password, current_bussiness,
                )
            else:
                db.execute(
                    f"UPDATE {table} SET bussiness = ? WHERE bussiness = ?",
                    new_bussiness, current_bussiness,
                )
        session["bussiness"] = new_bussiness
        return redirect(url_for("bussinessconsult"))

    return render_template(
        "bussinessedit.html",
        username=session["username"],
        puesto=session["puesto"],
        business=business,
    )


# ============================================================
# Employees
# ============================================================
def verify_bussiness_password(bussiness, password):
    business = db.execute(
        "SELECT bussiness_password FROM bussiness WHERE bussiness = ? LIMIT 1",
        bussiness,
    )
    if not business:
        business = db.execute(
            "SELECT bussiness_password FROM users WHERE bussiness = ? AND bussiness_password IS NOT NULL LIMIT 1",
            bussiness,
        )
    return bool(business and password and check_password_hash(business[0]["bussiness_password"], password))


@app.route("/employees", methods=["GET", "POST"])
def employees():
    if "id" not in session:
        return redirect("/login")
    if session.get("puesto") != "coordinator":
        return render_template("error.html", message="This page is only available to coordinators")

    bussiness = session["bussiness"]

    if request.method == "POST":
        action = request.form.get("action")
        bussiness_password = request.form.get("bussiness_password")
        if not verify_bussiness_password(bussiness, bussiness_password):
            return render_template("error.html", message="The password of the bussiness is not correct")

        if action == "add":
            username = request.form.get("username", "").strip()
            puesto = request.form.get("puesto")
            date = request.form.get("date")
            contract = request.form.get("contract", "").strip()
            salary = request.form.get("salary", "").strip()
            password = request.form.get("password")
            confirm_password = request.form.get("confirm_password")
            if not all((username, puesto, date, contract, salary, password, confirm_password)):
                return render_template("error.html", message="Complete all employee details")
            if password != confirm_password:
                return render_template("error.html", message="Employee passwords do not match")
            if puesto not in ("saler", "administrative", "coordinator"):
                return render_template("error.html", message="Choose a valid job position")
            if db.execute("SELECT id FROM users WHERE bussiness = ? AND username = ?", bussiness, username):
                return render_template("error.html", message="That user exists already")

            db.execute(
                "INSERT INTO users (username, hash, puesto, bussiness, date, contract, salary) VALUES (?, ?, ?, ?, ?, ?, ?)",
                username, generate_password_hash(password), puesto, bussiness, date, contract, salary,
            )
        elif action == "delete":
            employee_id = request.form.get("employee_id")
            employee = db.execute(
                "SELECT id FROM users WHERE id = ? AND bussiness = ? AND username IS NOT NULL",
                employee_id, bussiness,
            )
            if not employee:
                return render_template("error.html", message="That employee does not exist")
            if employee[0]["id"] == session["id"]:
                return render_template("error.html", message="You cannot delete your own active account")
            db.execute("DELETE FROM users WHERE id = ? AND bussiness = ?", employee_id, bussiness)
        else:
            return render_template("error.html", message="Choose a valid employee action")

        return redirect(url_for("employees"))

    return render_template(
        "employees.html",
        username=session["username"],
        puesto=session["puesto"],
        employees=db.execute(
            "SELECT id, username, puesto, date, contract, salary FROM users WHERE bussiness = ? AND username IS NOT NULL ORDER BY username",
            bussiness,
        ),
    )


# ============================================================
# Employee profile editor
# ============================================================
@app.route("/employeesedit/<int:employee_id>", methods=["GET", "POST"])
def employeesedit(employee_id):
    if "id" not in session:
        return redirect("/login")
    if session.get("puesto") != "coordinator":
        return render_template("error.html", message="This page is only available to coordinators")

    bussiness = session["bussiness"]
    employee = db.execute(
        "SELECT id, username, puesto, date, contract, salary FROM users WHERE id = ? AND bussiness = ? AND username IS NOT NULL",
        employee_id, bussiness,
    )
    if not employee:
        return render_template("error.html", message="That employee does not exist")

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        puesto = request.form.get("puesto")
        date = request.form.get("date")
        contract = request.form.get("contract", "").strip()
        salary = request.form.get("salary", "").strip()
        bussiness_password = request.form.get("bussiness_password")
        if not all((username, puesto, date, contract, salary, bussiness_password)):
            return render_template("error.html", message="Complete all employee details and the bussiness password")
        if puesto not in ("saler", "administrative", "coordinator"):
            return render_template("error.html", message="Choose a valid job position")
        if not verify_bussiness_password(bussiness, bussiness_password):
            return render_template("error.html", message="The password of the bussiness is not correct")
        duplicate = db.execute(
            "SELECT id FROM users WHERE bussiness = ? AND username = ? AND id != ?",
            bussiness, username, employee_id,
        )
        if duplicate:
            return render_template("error.html", message="That user exists already")

        db.execute(
            "UPDATE users SET username = ?, puesto = ?, date = ?, contract = ?, salary = ? WHERE id = ? AND bussiness = ?",
            username, puesto, date, contract, salary, employee_id, bussiness,
        )
        return redirect(url_for("employees"))

    return render_template(
        "employeesedit.html",
        username=session["username"],
        puesto=session["puesto"],
        employee=employee[0],
    )


if __name__ == "__main__":
    app.run(debug=True)
        
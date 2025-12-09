from flask import Flask
from db.database import init_db
from routes.main_routes import main_bp
from routes.computadoras_routes import computadoras_bp
from routes.tickets_routes import tickets_bp


app = Flask(__name__)
app.secret_key = "clave_super_secreta_para_colegio"

app.register_blueprint(main_bp)
app.register_blueprint(computadoras_bp, url_prefix="/computadoras")
app.register_blueprint(tickets_bp, url_prefix="/tickets")
app.secret_key = "clave-super-secreta"

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

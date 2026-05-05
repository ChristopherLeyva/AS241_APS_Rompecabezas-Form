import os
from flask import Flask, render_template, request
import psycopg2
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

app = Flask(__name__)

# Configuración de la base de datos AWS RDS
DB_HOST = os.getenv("DB_HOST")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_PORT = os.getenv("DB_PORT", "5432")

def get_db_connection():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            port=DB_PORT
        )
        return conn
    except Exception as e:
        print(f"Error conectando a AWS RDS: {e}")
        return None

def init_db():
    import time
    max_retries = 5
    for i in range(max_retries):
        conn = get_db_connection()
        if conn:
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS registros (
                    id SERIAL PRIMARY KEY,
                    nombre VARCHAR(100) NOT NULL,
                    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Base de datos local inicializada correctamente.")
            return
        else:
            print(f"Esperando a la base de datos... (intento {i+1}/{max_retries})")
            time.sleep(3)
    print("No se pudo conectar a la base de datos tras varios intentos.")

# Inicializar la tabla al arrancar
init_db()

@app.route("/", methods=["GET", "POST"])
def index():
    mensaje = ""
    if request.method == "POST":
        nombre = request.form.get("nombre")
        
        # Guardar en la base de datos AWS
        conn = get_db_connection()
        if conn:
            try:
                cur = conn.cursor()
                cur.execute("INSERT INTO registros (nombre) VALUES (%s)", (nombre,))
                conn.commit()
                cur.close()
                conn.close()
                mensaje = f"¡Hola {nombre}! Tus datos han sido guardados en la base de datos."
            except Exception as e:
                mensaje = f"Error al guardar: {str(e)}"
        else:
            mensaje = f"Hola {nombre}, pero no se pudo conectar a la base de datos."
            
    return render_template("index.html", mensaje=mensaje)

if __name__ == "__main__":
    # En Docker, escuchamos en todas las interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)

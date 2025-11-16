from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_cors import CORS
from datetime import datetime
from decimal import Decimal
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Permitir peticiones desde el frontend
CORS(app, origins=["http://127.0.0.1:5500", "http://localhost"], supports_credentials=True)

# ===========================
# 🧩 Conexión a la base de datos
# ===========================

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="paqueteria"
    )

# ===========================
# 🧩 LOGIN ADMINISTRADOR
# ===========================

@app.route("/login_admin", methods=["GET"])
def login_admin_page():
    return render_template("login_admin.html")


@app.route("/login_admin", methods=["POST"])
def login_admin():
    data = request.get_json()
    nombre = data.get("nombre")
    contrasena = data.get("contrasena")

    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    # Aquí asumimos que los administradores están en la tabla 'empleado'
    cursor.execute("SELECT * FROM empleado WHERE nombre = %s AND contrasena = %s", (nombre, contrasena))
    admin = cursor.fetchone()
    conexion.close()

    if admin and admin.get("es_admin") == 1:
        session["user_id"] = admin["id_empleado"]
        session["es_admin"] = True
        return jsonify({
            "exito": True,
            "mensaje": "Bienvenido administrador",
            "es_admin": True
        })
    else:
        return jsonify({
            "exito": False,
            "mensaje": "No eres administrador o credenciales incorrectas",
            "es_admin": False
        })
    


# ===========================
# 🧩 REGISTRO DE EMPLEADOS
# ===========================

@app.route("/registrar_empleado", methods=["POST"])
def registrar_empleado():
    conexion = None
    cursor = None
    try:
        data = request.get_json()

        # --- Datos de dirección ---
        direccion_data = {
            "numero": data.get("numero"),
            "calle": data.get("calle"),
            "colonia": data.get("colonia"),
            "municipio": data.get("municipio"),
            "estado": data.get("estado")
        }

        # --- Datos de empleado ---
        empleado_data = {
            "nombre": data.get("nombre"),
            "fecha_nacimiento": data.get("fecha_nacimiento"),
            "curp": data.get("curp"),
            "estado_civil": data.get("estado_civil"),
            "telefono": data.get("telefono"),
            "correo": data.get("correo"),
            "estudios": data.get("estudios"),
            "cargo": data.get("cargo"),
            "es_admin": data.get("es_admin", 0),
            "contrasena": data.get("contrasena")
        }

        # Validación básica
        if not all(direccion_data.values()) or not empleado_data["nombre"] or not empleado_data["curp"] or not empleado_data["correo"] or not empleado_data["contrasena"]:
            return jsonify({"exito": False, "mensaje": "Faltan datos obligatorios."}), 400

        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # --- Insertar en la tabla direccion ---
        sql_direccion = """
        INSERT INTO direccion (numero, calle, colonia, municipio, estado) 
        VALUES (%s, %s, %s, %s, %s)
        """
        valores_direccion = (
            direccion_data["numero"],
            direccion_data["calle"],
            direccion_data["colonia"],
            direccion_data["municipio"],
            direccion_data["estado"]
        )

        cursor.execute(sql_direccion, valores_direccion)
        id_direccion_fk = cursor.lastrowid

        # --- Insertar en la tabla empleado (ya incluye contrasena) ---
        sql_empleado = """
        INSERT INTO empleado 
        (nombre, fecha_nacimiento, curp, estado_civil, telefono, correo, estudios, cargo, es_admin, contrasena, id_direccion) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        valores_empleado = (
            empleado_data["nombre"],
            empleado_data["fecha_nacimiento"],
            empleado_data["curp"],
            empleado_data["estado_civil"],
            empleado_data["telefono"],
            empleado_data["correo"],
            empleado_data["estudios"],
            empleado_data["cargo"],
            empleado_data["es_admin"],
            empleado_data["contrasena"],
            id_direccion_fk
        )

        cursor.execute(sql_empleado, valores_empleado)
        id_nuevo_empleado = cursor.lastrowid

        conexion.commit()

        return jsonify({
            "exito": True,
            "mensaje": "Empleado y dirección registrados exitosamente.",
            "id_empleado": id_nuevo_empleado,
            "id_direccion_creada": id_direccion_fk
        }), 201

    except mysql.connector.Error as err:
        if conexion:
            conexion.rollback()
        print(f"Error de MySQL: {err}")
        return jsonify({"exito": False, "mensaje": f"Error de base de datos: {err.msg}"}), 500

    except Exception as e:
        if conexion:
            conexion.rollback()
        print(f"Error inesperado: {e}")
        return jsonify({"exito": False, "mensaje": "Error interno del servidor."}), 500

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()

#===============================
#edicion
#==============================
# =========================================
# 2. Editar empleado
# =========================================
@app.route("/editar_empleado", methods=["PUT"])
def editar_empleado():
    data = request.get_json()
    id_empleado = data.get("id_empleado")

    if not id_empleado:
        return jsonify({"exito": False, "mensaje": "Falta el ID del empleado."}), 400

    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        query = """
        UPDATE empleado
        SET telefono = %s, correo = %s, cargo = %s
        WHERE id_empleado = %s
        """
        valores = (data["telefono"], data["correo"], data["cargo"], id_empleado)
        cursor.execute(query, valores)
        conexion.commit()

        if cursor.rowcount > 0:
            return jsonify({"exito": True, "mensaje": "Empleado actualizado correctamente."})
        else:
            return jsonify({"exito": False, "mensaje": "Empleado no encontrado o sin cambios."})
    except Exception as e:
        return jsonify({"exito": False, "mensaje": str(e)})
    finally:
        cursor.close()
        conexion.close()

# =========================================
# 🗑️ 3. Eliminar empleado
# =========================================
@app.route("/eliminar_empleado/<int:id_empleado>", methods=["DELETE"])
def eliminar_empleado(id_empleado):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("DELETE FROM empleado WHERE id_empleado = %s", (id_empleado,))
        conexion.commit()

        if cursor.rowcount > 0:
            return jsonify({"exito": True, "mensaje": "Empleado eliminado correctamente."})
        else:
            return jsonify({"exito": False, "mensaje": "Empleado no encontrado."})
    except Exception as e:
        return jsonify({"exito": False, "mensaje": str(e)})
    finally:
        cursor.close()
        conexion.close()

# =========================================
#=======gestion paquetes
#=========================================
# =========================================
# 📦 GESTIÓN DE PAQUETES
# =========================================

# ======================================================
# 1️⃣ Registrar paquete
# ======================================================
@app.route("/registrar_paquete", methods=["POST"])
def registrar_paquete_api():
    conexion = None
    cursor = None
    try:
        data = request.get_json()

           # --- Datos de dirección ---
        direccion_data = {
            "numero": data.get("numero"),
            "calle": data.get("calle"),
            "colonia": data.get("colonia"),
            "municipio": data.get("municipio"),
            "estado": data.get("estado")
        }




        # --- Datos del paquete ---
        paquete_data = {
            "altura": data.get("altura"),
            "ancho": data.get("ancho"),
            "largo": data.get("largo"),
            "tipo": data.get("tipo"),
            "peso": data.get("peso"),
            "contenido": data.get("contenido"),
            "nombre_emisor": data.get("nombre_emisor"),
            "nombre_receptor": data.get("nombre_receptor"),
            "telefono_emisor": data.get("telefono_emisor"),
            "telefono_receptor": data.get("telefono_receptor"),
            "palabra_paquete": data.get("palabra_paquete"),
           
        }

        # Validación básica
        
        # Validación básica
        if not all(direccion_data.values()) or not paquete_data["peso"] or not paquete_data["altura"] or not paquete_data["ancho"] or not paquete_data["largo"]:
            return jsonify({"exito": False, "mensaje": "Faltan datos obligatorios."}), 400

        conexion = obtener_conexion()
        cursor = conexion.cursor()

        # --- Insertar en la tabla direccion ---
        sql_direccion = """
        INSERT INTO direccion (numero, calle, colonia, municipio, estado) 
        VALUES (%s, %s, %s, %s, %s)
        """
        valores_direccion = (
            direccion_data["numero"],
            direccion_data["calle"],
            direccion_data["colonia"],
            direccion_data["municipio"],
            direccion_data["estado"]
        )

        cursor.execute(sql_direccion, valores_direccion)
        id_direccion_fk = cursor.lastrowid


        # --- Insertar paquete ---
        sql = """
        INSERT INTO paquete (altura, ancho, largo, tipo, peso, contenido, nombre_emisor, nombre_receptor, telefono_emisor, telefono_receptor, palabra_paquete, id_direccion)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        valores = (
            paquete_data["altura"],
            paquete_data["ancho"],
            paquete_data["largo"],
            paquete_data["tipo"],
            paquete_data["peso"],
            paquete_data["contenido"],
            paquete_data["nombre_emisor"],
            paquete_data["nombre_receptor"],
            paquete_data["telefono_emisor"],
            paquete_data["telefono_receptor"],
            paquete_data["palabra_paquete"],
            id_direccion_fk
        )
        cursor.execute(sql, valores)
        conexion.commit()

        return jsonify({
            "exito": True,
            "mensaje": "Paquete registrado exitosamente.",
            "id_paquete": cursor.lastrowid
        }), 201

    except Exception as e:
        if conexion:
            conexion.rollback()
        print("Error en registrar_paquete:", e)
        return jsonify({"exito": False, "mensaje": "Error interno del servidor."}), 500

    finally:
        if cursor:
            cursor.close()
        if conexion:
            conexion.close()


# ======================================================
# 2️⃣ Editar paquete
# ======================================================
@app.route("/editar_paquete", methods=["PUT"])
def editar_paquete():
    try:
        data = request.get_json()
        id_paquete = data.get("id_paquete")

        if not id_paquete:
            return jsonify({"exito": False, "mensaje": "Falta el ID del paquete."}), 400

        conexion = obtener_conexion()
        cursor = conexion.cursor()

        sql = """
        UPDATE paquete
        SET peso = %s,
            tipo = %s,
            contenido = %s,
            palabra_paquete = %s
        WHERE id_paquete = %s
        """

        valores = (
            data.get("peso"),
            data.get("tipo"),
            data.get("contenido"),
            data.get("palabra_paquete"),
            id_paquete,
        )

        cursor.execute(sql, valores)
        conexion.commit()

        if cursor.rowcount > 0:
            return jsonify({"exito": True, "mensaje": "Paquete actualizado correctamente."}), 200
        else:
            return jsonify({"exito": False, "mensaje": "Paquete no encontrado o sin cambios."}), 404

    except Exception as e:
        print("Error en editar_paquete:", e)
        return jsonify({"exito": False, "mensaje": "Error interno del servidor."}), 500

    finally:
        cursor.close()
        conexion.close()



# ======================================================
# 3️⃣ Eliminar paquete
# ======================================================
@app.route("/eliminar_paquete/<int:id_paquete>", methods=["DELETE"])
def eliminar_paquete(id_paquete):
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        cursor.execute("DELETE FROM paquete WHERE id_paquete = %s", (id_paquete,))
        conexion.commit()

        if cursor.rowcount > 0:
            return jsonify({"exito": True, "mensaje": "Paquete eliminado correctamente."})
        else:
            return jsonify({"exito": False, "mensaje": "Paquete no encontrado."})

    except Exception as e:
        print("Error en eliminar_paquete:", e)
        return jsonify({"exito": False, "mensaje": str(e)})

    finally:
        cursor.close()
        conexion.close()


#============================
#Ingresos a html
#============================
# ===================
# ====================================
# 🧩 DASHBOARD ADMIN
# ====================================
@app.route("/admin_dashboard", methods=["GET"])
def admin_dashboard():
    if 'user_id' not in session or not session.get('es_admin', False):
        return redirect(url_for("login_admin_page"))
    return render_template("admin_dashboard.html")

# ✅ Esta ruta permite abrir el formulario desde el navegador
@app.route("/registrar_empleado", methods=["GET"])
def registrar_empleado_form():
    if 'user_id' not in session or not session.get('es_admin', False):
        return redirect(url_for("login_admin_page"))
    return render_template("registrar_empleado.html")
####esta tambien permite usar el link de registrar paquetes
@app.route("/registrar_paquete", methods=["GET"])
def registrar_paquete():
    if 'user_id' not in session or not session.get('es_admin', False):
        return redirect(url_for("login_admin_page"))
    return render_template("registrar_paquete.html")




# ===========================
# 🧩 MAIN
# ===========================

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

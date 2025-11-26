from flask import Flask, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)  #Definimos 'app'

#Configuración de la BD 
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/CavoshCafe'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)   #Definimos'db'


#LISTAR CAFES
@app.route('/api/cafes', methods=['GET'])
def get_cafes():
    try:
        sql = text("CALL sp_getCafes()")
        result = db.session.execute(sql)
        cafes = []
        for row in result.mappings():
            cafes.append({
                "id": row['id'],
                "distrito": row['Distrito'],
                "horario": row['Horario'],
                "direccion": row['Direccion'],
                "latitud": row['Latitud'],
                "longitud": row['Longitud'],
                "google_map": row['GoogleMap']
            })
        return ({"ok":True, "content": cafes, "message": "Lista obtenida"}), 200
    except Exception as e:
        return ({"ok": False, "message": str(e)}), 500

#REGISTRO
@app.route('/api/cliente', methods=['POST'])
def gestionar_cliente():
    try:
        data = request.json
        params = {
            'id': data.get('id', 0),
            'nombres': data.get('nombres'),
            'correo': data.get('correo'),
            'password': data.get('password')
        }
        sql = text("CALL sp_setCliente(:id, :nombres, :correo, :password)")
        result = db.session.execute(sql, params)
        db.session.commit()
        fila = result.mappings().one_or_none()
        if fila and 'error' in fila:
            return ({"ok": False, "message": fila['error']}), 400
        return ({"ok": True, "content": dict(fila) if fila else None, "message": "Registro exitoso"}), 201
    except Exception as e:
        return ({"ok": False, "message": str(e)}), 500
    
#LOGIN
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        sql = text("CALL sp_getCliente(:correo, :password)")
        result = db.session.execute(sql, {'correo': data.get('correo'), 'password': data.get('password')})
        cliente = result.mappings().one_or_none()
        if cliente:
            return ({"ok": True, "content": dict(cliente), "message": "Bienvenido"}), 200
        else:
            return ({"ok": False, "message": "Credenciales incorrectas"}), 401
    except Exception as e:
        return ({"ok": False, "message": str(e)}), 500
 

#GENERAR CÓDIGO
@app.route('/api/cliente/codigo', methods=['POST'])
def generar_codigo():
    try:
        data = request.json
        sql = text("CALL sp_getClienteCodigo(:correo)")
        result = db.session.execute(sql, {'correo': data.get('correo')})
        db.session.commit()
        fila = result.mappings().one_or_none()
        if fila and 'error' in fila:
            return ({"ok": False, "message": fila['error']}), 404
        return ({"ok": True, "content": dict(fila), "message": "Código generado"}), 200
    except Exception as e:
        return ({"ok": False, "message": str(e)}), 500

#VALIDAR CÓDIGO
@app.route('/api/cliente/validar', methods=['POST'])
def validar_codigo():
    try:
        data = request.json
        sql = text("CALL sp_getClienteCodigoValidar(:id, :codigo)")
        result = db.session.execute(sql, {'id': data.get('id'), 'codigo': data.get('codigo')})
        # Esto nos devuelve una tupla simple (ej: (5,))
        fila = result.first()
        if fila is None or fila[0] is None:
             return ({
                 "ok": False, 
                 "message": "El Codigo es inválido o usuario no encontrado"
            }), 404

        minutos_restantes = fila[0]

        if minutos_restantes >= 5:
            return ({
                "ok": True, 
                "message": f"Válido. Expira en {minutos_restantes} min."
            }), 200
        else:
            return ({
                "ok": False, 
                "message": "El codigo ha expirado."
            }), 400

    except Exception as e:
        return ({"ok": False, "message": str(e)}), 500

#EJECUTAR LA APP
if __name__ == '__main__':
    app.run(debug=True, port=5000)
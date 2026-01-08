from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'clave_secreta_reemplazar_luego' 

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    scores = db.relationship('Score', backref='player', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    value = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


class CentroReciclaje(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    material = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():
    db.create_all()



@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and user.check_password(request.form.get('password')):
            login_user(user)
            return redirect(url_for('index'))
        flash('Acceso fallido. Revisa tu usuario y contraseña.', 'danger')
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form.get('username')).first():
            flash('El usuario ya existe.', 'danger')
            return redirect(url_for('registro'))
        user = User(username=request.form.get('username'))
        user.set_password(request.form.get('password'))
        db.session.add(user)
        db.session.commit()
        flash('¡Cuenta creada!', 'success')
        return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/como_se_produce')
@login_required
def como_se_produce():
    return render_template('como_se_produce.html')

@app.route('/que_podemos_hacer')
@login_required
def que_podemos_hacer():
    return render_template('que_podemos_hacer.html')

@app.route('/mapa_contenedores')
@login_required
def mapa_contenedores():
    return render_template('mapa_contenedores.html')

@app.route('/campanas', methods=['GET', 'POST'])
@login_required
def campanas():
    if request.method == 'POST':
        flash(f'¡Registro exitoso para {request.form.get("volunteer_name")}!', 'success')
        return redirect(url_for('campanas'))
    return render_template('campanas.html')

@app.route('/juego')
@login_required
def juego_dinamico():
    return render_template('cuestionario.html')



@app.route('/busquedas', methods=['GET', 'POST'])
@login_required
def busquedas():
    resultados = CentroReciclaje.query.all()
    termino = ""
    if request.method == 'POST':
        termino = request.form.get('query', '')
        resultados = CentroReciclaje.query.filter(
            (CentroReciclaje.nombre.contains(termino)) | 
            (CentroReciclaje.material.contains(termino))
        ).all()
    return render_template('busquedas.html', resultados=resultados, termino=termino)

@app.route('/agregar_centro', methods=['POST'])
@login_required
def agregar_centro():
    nombre = request.form.get('nombre')
    material = request.form.get('material')
    direccion = request.form.get('direccion')
    
    nuevo = CentroReciclaje(nombre=nombre, material=material, direccion=direccion)
    db.session.add(nuevo)
    db.session.commit()
    flash('¡Centro de reciclaje agregado!', 'success')
    return redirect(url_for('busquedas'))

@app.route('/eliminar_centro/<int:id>')
@login_required
def eliminar_centro(id):
    centro = CentroReciclaje.query.get_or_404(id)
    db.session.delete(centro)
    db.session.commit()
    flash('Centro eliminado correctamente.', 'info')
    return redirect(url_for('busquedas'))

@app.route('/que_es_reciclaje')
@login_required
def que_es_reciclaje():
    return render_template('que_es_reciclaje.html')

if __name__ == '__main__':
    app.run(debug=True)
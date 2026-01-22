from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mamat_key_123'
DATABASE = os.path.join(app.instance_path, 'rental.db')

def get_db_connection():
    if not os.path.exists(app.instance_path):
        os.makedirs(app.instance_path)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DATABASE):
        conn = get_db_connection()
        conn.execute('''
            CREATE TABLE IF NOT EXISTS penyewa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                nik TEXT UNIQUE NOT NULL,
                alamat_lengkap TEXT NOT NULL
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS motor (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                merk TEXT NOT NULL,
                plat_nomor TEXT UNIQUE NOT NULL,
                status TEXT DEFAULT 'Tersedia',
                id_penyewa INTEGER,
                FOREIGN KEY (id_penyewa) REFERENCES penyewa (id)
            )
        ''')
        conn.commit()
        conn.close()
    else:
        # Cleanup existing data if needed (data migration for existing rows)
        conn = get_db_connection()
        conn.execute("UPDATE motor SET status = 'Tersedia' WHERE status IS NULL")
        conn.commit()
        conn.close()

init_db()

# Routes
@app.route('/')
def index():
    conn = get_db_connection()
    motors = conn.execute('''
        SELECT m.*, COALESCE(m.status, 'Tersedia') as status, p.nama as nama_penyewa 
        FROM motor m 
        LEFT JOIN penyewa p ON m.id_penyewa = p.id
    ''').fetchall()
    conn.close()
    return render_template('index.html', motors=motors)

# Renter Management
@app.route('/penyewa')
def list_penyewa():
    conn = get_db_connection()
    penyewa_list = conn.execute('SELECT * FROM penyewa').fetchall()
    conn.close()
    return render_template('penyewa.html', penyewa_list=penyewa_list)

@app.route('/penyewa/add', methods=['POST'])
def add_penyewa():
    nama = request.form.get('nama')
    nik = request.form.get('nik')
    alamat = request.form.get('alamat')
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO penyewa (nama, nik, alamat_lengkap) VALUES (?, ?, ?)',
                     (nama, nik, alamat))
        conn.commit()
        flash('Penyewa berhasil ditambahkan!')
    except sqlite3.IntegrityError:
        flash('NIK sudah terdaftar!')
    finally:
        conn.close()
    return redirect(url_for('list_penyewa'))

@app.route('/penyewa/edit/<int:id>', methods=['POST'])
def edit_penyewa(id):
    nama = request.form.get('nama')
    nik = request.form.get('nik')
    alamat = request.form.get('alamat')
    
    conn = get_db_connection()
    conn.execute('UPDATE penyewa SET nama = ?, nik = ?, alamat_lengkap = ? WHERE id = ?',
                 (nama, nik, alamat, id))
    conn.commit()
    conn.close()
    flash('Data penyewa diperbarui!')
    return redirect(url_for('list_penyewa'))

@app.route('/penyewa/delete/<int:id>')
def delete_penyewa(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM penyewa WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Penyewa berhasil dihapus!')
    return redirect(url_for('list_penyewa'))

# Motor Management
@app.route('/motor')
def list_motor():
    conn = get_db_connection()
    motors = conn.execute('''
        SELECT m.*, COALESCE(m.status, 'Tersedia') as status, p.nama as nama_penyewa 
        FROM motor m 
        LEFT JOIN penyewa p ON m.id_penyewa = p.id
    ''').fetchall()
    penyewa_list = conn.execute('SELECT * FROM penyewa').fetchall()
    conn.close()
    return render_template('motor.html', motors=motors, penyewa_list=penyewa_list)

@app.route('/motor/add', methods=['POST'])
def add_motor():
    nama = request.form.get('nama')
    merk = request.form.get('merk')
    plat = request.form.get('plat')
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO motor (nama, merk, plat_nomor) VALUES (?, ?, ?)',
                     (nama, merk, plat))
        conn.commit()
        flash('Motor berhasil ditambahkan!')
    except sqlite3.IntegrityError:
        flash('Plat nomor sudah terdaftar!')
    finally:
        conn.close()
    return redirect(url_for('list_motor'))

@app.route('/motor/edit/<int:id>', methods=['POST'])
def edit_motor(id):
    nama = request.form.get('nama')
    merk = request.form.get('merk')
    plat = request.form.get('plat')
    
    conn = get_db_connection()
    conn.execute('UPDATE motor SET nama = ?, merk = ?, plat_nomor = ? WHERE id = ?',
                 (nama, merk, plat, id))
    conn.commit()
    conn.close()
    flash('Data motor diperbarui!')
    return redirect(url_for('list_motor'))

@app.route('/motor/delete/<int:id>')
def delete_motor(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM motor WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Motor berhasil dihapus!')
    return redirect(url_for('list_motor'))

@app.route('/motor/sewa/<int:id>', methods=['POST'])
def sewa_motor(id):
    id_penyewa = request.form.get('id_penyewa')
    conn = get_db_connection()
    conn.execute('UPDATE motor SET id_penyewa = ?, status = "Disewa" WHERE id = ?',
                 (id_penyewa, id))
    conn.commit()
    conn.close()
    flash('Motor berhasil disewa!')
    return redirect(url_for('index'))

@app.route('/motor/kembali/<int:id>')
def kembali_motor(id):
    conn = get_db_connection()
    conn.execute('UPDATE motor SET id_penyewa = NULL, status = "Tersedia" WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Motor telah dikembalikan!')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

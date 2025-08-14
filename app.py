from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "replace_this_with_a_secure_key"
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # disable static caching in development

DB = 'students.db'

def get_db_connection():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists(DB):
        conn = get_db_connection()
        conn.execute('''
            CREATE TABLE students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                course TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()

init_db()

@app.context_processor
def inject_static_version():
    try:
        css_path = os.path.join(app.static_folder or 'static', 'style.css')
        version = int(os.path.getmtime(css_path))
    except Exception:
        version = 1
    return dict(static_version=version)

@app.route('/')
def index():
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students ORDER BY id DESC').fetchall()
    conn.close()
    return render_template('index.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        course = request.form.get('course', '').strip()

        # Enhanced validation with specific error messages
        errors = []
        
        # Name validation
        if not name:
            errors.append('Name is required.')
        elif len(name) < 2:
            errors.append('Name must be at least 2 characters long.')
        elif len(name) > 50:
            errors.append('Name must be 50 characters or less.')
        elif not name.replace(' ', '').isalpha():
            errors.append('Name can only contain letters and spaces.')
        
        # Email validation
        if not email:
            errors.append('Email is required.')
        elif '@' not in email or '.' not in email:
            errors.append('Please enter a valid email address.')
        elif len(email) > 100:
            errors.append('Email address is too long.')
        
        # Course validation
        if not course:
            errors.append('Course selection is required.')
        elif course not in ['Computer Science', 'Engineering', 'Business Administration', 
                           'Mathematics', 'Physics', 'Chemistry', 'Biology', 'Psychology', 
                           'Economics', 'Literature', 'History', 'Art', 'Music', 'Other']:
            errors.append('Please select a valid course from the dropdown.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('add'))

        # If validation passes, try to save to database
        conn = get_db_connection()
        try:
            conn.execute('INSERT INTO students (name, email, course) VALUES (?, ?, ?)',
                         (name, email, course))
            conn.commit()
            flash(f'Student "{name}" added successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Email address already exists. Please use a different email.', 'danger')
        except Exception as e:
            flash('An error occurred while saving the student. Please try again.', 'danger')
        finally:
            conn.close()

        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        course = request.form.get('course', '').strip()

        # Enhanced validation with specific error messages
        errors = []
        
        # Name validation
        if not name:
            errors.append('Name is required.')
        elif len(name) < 2:
            errors.append('Name must be at least 2 characters long.')
        elif len(name) > 50:
            errors.append('Name must be 50 characters or less.')
        elif not name.replace(' ', '').isalpha():
            errors.append('Name can only contain letters and spaces.')
        
        # Email validation
        if not email:
            errors.append('Email is required.')
        elif '@' not in email or '.' not in email:
            errors.append('Please enter a valid email address.')
        elif len(email) > 100:
            errors.append('Email address is too long.')
        
        # Course validation
        if not course:
            errors.append('Course selection is required.')
        elif course not in ['Computer Science', 'Engineering', 'Business Administration', 
                           'Mathematics', 'Physics', 'Chemistry', 'Biology', 'Psychology', 
                           'Economics', 'Literature', 'History', 'Art', 'Music', 'Other']:
            errors.append('Please select a valid course from the dropdown.')

        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('edit', id=id))

        # If validation passes, try to update database
        conn = get_db_connection()
        try:
            conn.execute('UPDATE students SET name = ?, email = ?, course = ? WHERE id = ?',
                         (name, email, course, id))
            conn.commit()
            flash(f'Student "{name}" updated successfully!', 'success')
        except sqlite3.IntegrityError:
            flash('Email address already exists. Please use a different email.', 'danger')
        except Exception as e:
            flash('An error occurred while updating the student. Please try again.', 'danger')
        finally:
            conn.close()

        return redirect(url_for('index'))

    return render_template('edit.html', student=student)

@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete(id):
    conn = get_db_connection()
    student = conn.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    conn.close()
    
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('index'))

    if request.method == 'POST':
        conn = get_db_connection()
        conn.execute('DELETE FROM students WHERE id = ?', (id,))
        conn.commit()
        conn.close()
        flash(f'Student "{student["name"]}" has been deleted successfully.', 'success')
        return redirect(url_for('index'))
    
    return render_template('delete.html', student=student)

if __name__ == '__main__':
    app.run(debug=True)

import os
import time
import pymysql
from flask import Flask, request, jsonify
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)

DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'books-db'),
    'port': int(os.environ.get('DB_PORT', 3306)),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', 'rootpassword'),
    'database': os.environ.get('DB_NAME', 'books_db'),
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db():
    retries = 5
    for i in range(retries):
        try:
            return pymysql.connect(**DB_CONFIG)
        except pymysql.err.OperationalError:
            if i < retries - 1:
                time.sleep(3)
            else:
                raise


# ── Books ──────────────────────────────────────────────────────────────────

@app.route('/books', methods=['GET'])
def get_books():
    search = request.args.get('q', '')
    conn = get_db()
    with conn.cursor() as cursor:
        if search:
            cursor.execute(
                'SELECT * FROM books WHERE title LIKE %s OR author LIKE %s ORDER BY title',
                (f'%{search}%', f'%{search}%')
            )
        else:
            cursor.execute('SELECT * FROM books ORDER BY title')
        books = cursor.fetchall()
    conn.close()
    return jsonify(books), 200


@app.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute('SELECT * FROM books WHERE id = %s', (book_id,))
        book = cursor.fetchone()
    conn.close()
    if not book:
        return jsonify({'error': 'Book not found'}), 404
    return jsonify(book), 200


# ── Reviews ────────────────────────────────────────────────────────────────

@app.route('/books/<int:book_id>/reviews', methods=['GET'])
def get_reviews(book_id):
    conn = get_db()
    with conn.cursor() as cursor:
        cursor.execute(
            'SELECT * FROM reviews WHERE book_id = %s ORDER BY created_at DESC',
            (book_id,)
        )
        reviews = cursor.fetchall()
    conn.close()
    return jsonify(reviews), 200


@app.route('/reviews', methods=['POST'])
def create_review():
    data = request.get_json()
    book_id = data.get('book_id')
    user_id = data.get('user_id')
    username = data.get('username')
    rating = data.get('rating')
    comment = data.get('comment', '')

    if book_id is None or user_id is None or not username or rating is None:
        return jsonify({'error': 'Missing fields'}), 400

    if not (0 <= int(rating) <= 5):
        return jsonify({'error': 'Rating must be between 0 and 5'}), 400

    conn = get_db()
    with conn.cursor() as cursor:
        # Check book exists
        cursor.execute('SELECT id FROM books WHERE id = %s', (book_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({'error': 'Book not found'}), 404

        cursor.execute(
            'INSERT INTO reviews (book_id, user_id, username, rating, comment) VALUES (%s, %s, %s, %s, %s)',
            (book_id, user_id, username, rating, comment)
        )
        review_id = cursor.lastrowid

        # Recalculate average in DB
        cursor.execute(
            'SELECT AVG(rating) as avg_r, COUNT(*) as cnt FROM reviews WHERE book_id = %s',
            (book_id,)
        )
        result = cursor.fetchone()
        avg_rating = round(float(result['avg_r']), 2)
        review_count = int(result['cnt'])

        cursor.execute(
            'UPDATE books SET avg_rating = %s, review_count = %s WHERE id = %s',
            (avg_rating, review_count, book_id)
        )

    conn.commit()
    conn.close()

    return jsonify({
        'message': 'Review created',
        'review_id': review_id,
        'new_avg': avg_rating,
        'review_count': review_count
    }), 201


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'}), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)

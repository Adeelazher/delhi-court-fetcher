from flask import Flask, render_template, request, send_file, g
import requests, sqlite3, os, logging, time
from bs4 import BeautifulSoup

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "data.db")
RAW_DIR = os.path.join(BASE_DIR, "raw_responses")
os.makedirs(RAW_DIR, exist_ok=True)

logging.basicConfig(filename=os.path.join(BASE_DIR, "logs.txt"), level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")

app = Flask(__name__)

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS queries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_type TEXT,
        case_number TEXT,
        filing_year TEXT,
        timestamp INTEGER,
        raw_path TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS parsed_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        query_id INTEGER,
        parties TEXT,
        filing_date TEXT,
        next_hearing TEXT,
        latest_pdf TEXT,
        FOREIGN KEY(query_id) REFERENCES queries(id)
    )''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/search', methods=['POST'])
def search():
    case_type = request.form.get('case_type')
    case_number = request.form.get('case_number')
    filing_year = request.form.get('filing_year')

    # NOTE: This is a best-effort scraper for demonstration.
    # Delhi High Court uses dynamic pages; for robust scraping, use Playwright.
    search_url = "https://delhihighcourt.nic.in/"  # placeholder homepage
    params = {'case_no': case_number, 'year': filing_year, 'case_type': case_type}
    try:
        resp = requests.get(search_url, params=params, timeout=15)
        raw_name = f"raw_{int(time.time())}.html"
        raw_path = os.path.join(RAW_DIR, raw_name)
        with open(raw_path, 'w', encoding='utf-8') as f:
            f.write(resp.text)

        # Log query
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO queries(case_type, case_number, filing_year, timestamp, raw_path) VALUES(?,?,?,?,?)",
                    (case_type, case_number, filing_year, int(time.time()), raw_name))
        qid = cur.lastrowid
        conn.commit()

        # Very simple parsing attempt (demo)
        soup = BeautifulSoup(resp.text, 'html.parser')
        parties = " / ".join([p.get_text(strip=True) for p in soup.select('.party')]) or "N/A"
        filing_date = soup.select_one('.filing-date').get_text(strip=True) if soup.select_one('.filing-date') else "N/A"
        next_hearing = soup.select_one('.next-hearing').get_text(strip=True) if soup.select_one('.next-hearing') else "N/A"
        pdf_link = None
        a = soup.find('a', href=True, text=lambda t: t and 'Order' in t or 'Judgment' in t)
        if a:
            pdf_link = a['href']

        cur.execute("INSERT INTO parsed_results(query_id, parties, filing_date, next_hearing, latest_pdf) VALUES(?,?,?,?,?)",
                    (qid, parties, filing_date, next_hearing, pdf_link))
        conn.commit()

        return render_template('result.html', parties=parties, filing_date=filing_date,
                               next_hearing=next_hearing, pdf_link=pdf_link, raw_path=raw_name)
    except Exception as e:
        logging.exception("Search failed")
        return render_template('error.html', message=str(e))

@app.route('/download/<path:raw_name>')
def download_raw(raw_name):
    p = os.path.join(RAW_DIR, raw_name)
    if os.path.exists(p):
        return send_file(p, as_attachment=True)
    return "Not found", 404

if __name__ == '__main__':
    app.run(debug=True)

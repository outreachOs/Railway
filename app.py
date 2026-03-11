"""
app.py — Flask backend for Railway
Fixed for Railway deployment
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import json
import time
import threading
import asyncio
import os
from scraper import find_businesses, analyse_site
from emailgen import generate_email

app = Flask(__name__, static_folder='.')
CORS(app)

# Use PORT from environment (Railway sets this)
PORT = int(os.environ.get('PORT', 5000))
DB_PATH = 'outreach_database.db'
jobs = {}


def init_db():
    """Initialize database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS businesses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        domain TEXT UNIQUE,
        email TEXT,
        phone TEXT,
        address TEXT,
        city TEXT,
        rating TEXT,
        reviews INTEGER DEFAULT 0,
        seo_score INTEGER DEFAULT 0,
        seo_issues TEXT,
        word_count INTEGER DEFAULT 0,
        has_schema BOOLEAN DEFAULT 0,
        mobile_viewport BOOLEAN DEFAULT 0,
        first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'pending'
    )''')
    conn.commit()
    conn.close()
    print("[DB] ✅ Database initialized")


def save_to_db(business):
    """Save business to database (prevents duplicates)"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    domain = business.get('website', '').replace('https://','').replace('http://','').replace('www.','').split('/')[0]
    
    if not domain:
        conn.close()
        return
    
    c.execute('SELECT id, seo_score FROM businesses WHERE domain = ?', (domain,))
    existing = c.fetchone()
    
    if existing:
        existing_id, existing_score = existing
        new_score = business.get('seoScore', 0)
        
        if new_score != existing_score or business.get('email'):
            c.execute('''UPDATE businesses SET 
                email = COALESCE(NULLIF(?, ''), email),
                phone = COALESCE(NULLIF(?, ''), phone),
                seo_score = ?,
                seo_issues = ?,
                word_count = ?,
                has_schema = ?,
                mobile_viewport = ?,
                last_updated = ?
                WHERE domain = ?''',
                (business.get('email',''), business.get('phone',''), new_score,
                 json.dumps(business.get('seoIssues',[])), business.get('wordCount',0),
                 business.get('hasSchema',False), business.get('mobileViewport',False),
                 now, domain))
            print(f"[DB] Updated: {domain}")
        else:
            print(f"[DB] Skipped duplicate: {domain}")
    else:
        c.execute('''INSERT INTO businesses 
            (name, domain, email, phone, address, city, rating, reviews, seo_score, 
             seo_issues, word_count, has_schema, mobile_viewport, first_seen, last_updated)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
            (business.get('name',''), domain, business.get('email',''), business.get('phone',''),
             business.get('address',''), business.get('city',''), business.get('rating',''),
             business.get('reviews',0), business.get('seoScore',0),
             json.dumps(business.get('seoIssues',[])), business.get('wordCount',0),
             business.get('hasSchema',False), business.get('mobileViewport',False), now, now))
        print(f"[DB] Added: {domain}")
    
    conn.commit()
    conn.close()


def pipeline(job_id, trade, city, count, email_type):
    """Main processing pipeline"""
    job = jobs[job_id]
    
    try:
        job['log'].append(f"🔍 Searching for {trade} in {city}...")
        businesses = asyncio.run(find_businesses(trade, city, count))
        job['log'].append(f"✅ Found {len(businesses)} businesses")
        job['total'] = len(businesses)
        
        for i, biz in enumerate(businesses):
            job['progress'] = i + 1
            job['log'].append(f"[{i+1}/{len(businesses)}] {biz.get('name', 'Unknown')}...")
            
            if biz.get('website'):
                analysis = asyncio.run(analyse_site(biz['website']))
                biz.update(analysis)
            
            save_to_db(biz)
            
            if biz.get('email'):
                job['log'].append(f"  → Generating email...")
                email_result = asyncio.run(generate_email(biz, city, email_type))
                
                if email_result.get('subject'):
                    biz['subject'] = email_result['subject']
                    biz['body'] = email_result['body']
                    biz['status'] = 'ready'
                    job['log'].append(f"  ✅ Ready")
                else:
                    biz['status'] = 'flagged'
                    job['log'].append(f"  ⚠️ Flagged")
            else:
                biz['status'] = 'no_email'
                job['log'].append(f"  ❌ No email")
            
            job['leads'].append(biz)
        
        job['status'] = 'complete'
        job['log'].append(f"🎉 Done! {len([l for l in job['leads'] if l.get('status')=='ready'])} ready")
        
    except Exception as e:
        job['status'] = 'error'
        job['log'].append(f"❌ Error: {str(e)}")
        print(f"[Pipeline] ERROR: {e}")


# Routes
@app.route('/')
def index():
    """Serve the dashboard"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files"""
    return send_from_directory('.', path)

@app.route('/api/search', methods=['POST'])
def search():
    """Start search job"""
    data = request.json
    job_id = str(int(time.time() * 1000))
    
    jobs[job_id] = {
        'id': job_id,
        'status': 'running',
        'progress': 0,
        'total': 0,
        'log': [],
        'leads': []
    }
    
    thread = threading.Thread(
        target=pipeline,
        args=(job_id, data['trade'], data['city'], data['count'], data.get('emailType', 'cold'))
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'job_id': job_id})

@app.route('/api/job/<job_id>', methods=['GET'])
def get_job(job_id):
    """Poll job status"""
    if job_id == 'test':
        return jsonify({'status': 'ok'}), 200
    
    job = jobs.get(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    
    return jsonify(job)

@app.route('/api/generate-call-script', methods=['POST'])
def generate_call_script():
    """Generate AI call script"""
    from callscript import generate_call_script_ai
    
    data = request.json
    company = data.get('company', {})
    location = data.get('location', 'Leicester')
    
    try:
        result = asyncio.run(generate_call_script_ai(company, location))
        return jsonify(result)
    except Exception as e:
        print(f"[CallScript] ERROR: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/database', methods=['GET'])
def get_database():
    """Get all businesses"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM businesses ORDER BY last_updated DESC')
    rows = c.fetchall()
    conn.close()
    
    businesses = []
    for row in rows:
        biz = dict(row)
        if biz.get('seo_issues'):
            try:
                biz['seoIssues'] = json.loads(biz['seo_issues'])
            except:
                biz['seoIssues'] = []
        biz['seoScore'] = biz.get('seo_score', 0)
        biz['firstSeen'] = biz.get('first_seen', '')
        businesses.append(biz)
    
    return jsonify(businesses)

@app.route('/api/database/<int:biz_id>', methods=['PATCH'])
def update_business(biz_id):
    """Update business status"""
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE businesses SET status = ?, last_updated = ? WHERE id = ?',
              (data.get('status', 'pending'), time.strftime('%Y-%m-%d %H:%M:%S'), biz_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/api/database/<int:biz_id>', methods=['DELETE'])
def delete_business(biz_id):
    """Delete business"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM businesses WHERE id = ?', (biz_id,))
    conn.commit()
    conn.close()
    print(f"[DB] Deleted ID: {biz_id}")
    return jsonify({'success': True})

@app.route('/health', methods=['GET'])
def health():
    """Health check for Railway"""
    return jsonify({'status': 'healthy', 'service': 'OutreachOS'}), 200


if __name__ == '__main__':
    print(f"[Server] 🚀 Starting on port {PORT}...")
    init_db()
    app.run(host='0.0.0.0', port=PORT, debug=False)

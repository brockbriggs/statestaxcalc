from flask import Flask, render_template, request, jsonify, abort
import json
from config import SECRET_KEY
import markdown
from data.blog_posts import blogs
from datetime import datetime
import taxcalc

app = Flask(__name__)
app.config['SECRET_KEY'] = SECRET_KEY

with open('data/states.json') as f:
    STATES = json.load(f)['states']

@app.route('/')
def home():
    return render_template('index.html', states=STATES)

@app.route('/tax-calculator/<slug>')
def state_page(slug):
    state = next((s for s in STATES if s['slug'] == slug), None)
    if not state:
        abort(404)
    
    # Filter for blogs that mention this state's name
    related_blogs = [
        post for post in blogs 
        if state['name'].lower() in post['title'].lower() 
        or state['name'].lower() in post['content'].lower()
    ]
    
    # Fallback to general guides if no state-specific match
    if not related_blogs:
        related_blogs = blogs[:3]

    return render_template(
        'state_calculator.html', 
        state=state, 
        states=STATES, 
        related_blogs=related_blogs[:3]
    )

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json(silent=True) or {}
    try:
        income = float(data.get('income', 0) or 0)
    except (TypeError, ValueError):
        return jsonify({'error': 'invalid income'}), 400
    state = next((s for s in STATES if s['slug'] == data.get('state_slug')), None)
    r = taxcalc.calculate(
        income,
        filing=data.get('filing_status', 'single'),
        is_1099=bool(data.get('is_1099', False)),
        state=state,
        overtime_premium=data.get('overtime_premium', 0),
        tips=data.get('tips', 0),
        seniors=data.get('seniors', 0),
    )
    # Legacy keys kept for calculator.js
    r['federal_tax'] = r['federal_income_tax']
    r['fica_tax'] = r['payroll']['total']
    r['se_tax_only'] = r['payroll']['total'] if r['is_1099'] else 0.0
    return jsonify(r)

@app.route('/blog')
def blog_index():
    return render_template('blog_index.html', blogs=blogs)


@app.route('/all-calculators')
def all_calculators():
    # Sort states alphabetically for the directory page
    sorted_states = sorted(STATES, key=lambda x: x['name'])
    return render_template('all_calculators.html', states=sorted_states)

@app.route('/blog/<slug>')
def blog_post(slug):
    post = next((p for p in blogs if p['slug'] == slug), None)
    if not post:
        abort(404)
    
    html_content = markdown.markdown(post['content'], extensions=['tables', 'fenced_code'])
    
    try:
        nice_date = datetime.strptime(post['date'], '%Y-%m-%d').strftime('%B %d, %Y')
    except:
        nice_date = post['date']
    
    return render_template('blog_post.html', 
                           post=post, 
                           content=html_content,
                           nice_date=nice_date,
                           blogs=blogs)

@app.route('/compare')
def compare():
    # Get slugs from the URL query params: /compare?states=texas,california,new-york
    slugs = request.args.get('states', '').split(',')
    # Find matching states in your data
    selected_states = [s for s in STATES if s['slug'] in slugs]
    
    return render_template('compare.html', selected_states=selected_states)

@app.route('/compare/<state1>-vs-<state2>')
def compare_specific(state1, state2):
    # Logic to fetch both states and redirect/render the compare page
    return render_template('compare.html', selected_states=[s for s in STATES if s['slug'] in [state1, state2]])

@app.route('/sitemap.xml')
def sitemap():
    # Use your actual production domain for SEO
    domain = "https://statestaxcalc.com"
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n'
    xml += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # 1. Add Homepage
    xml += f'  <url><loc>{domain}/</loc><priority>1.0</priority></url>\n'
    
    # 2. Add All-Calculators Directory
    xml += f'  <url><loc>{domain}/all-calculators</loc><priority>0.9</priority></url>\n'
    
    # 3. Add Blog Index
    xml += f'  <url><loc>{domain}/blog</loc><priority>0.9</priority></url>\n'

    # Add this inside the sitemap() route in app.py
    xml += f'  <url><loc>{domain}/compare</loc><priority>0.9</priority></url>\n'
    
    # 4. Add State Calculator Pages
    for s in STATES:
        xml += f'  <url><loc>{domain}/tax-calculator/{s["slug"]}</loc><priority>0.8</priority></url>\n'
    
    # 5. Add All Blog Posts
    for post in blogs:
        xml += f'  <url><loc>{domain}/blog/{post["slug"]}</loc><priority>0.7</priority></url>\n'
        
    xml += '</urlset>'
    return xml, 200, {'Content-Type': 'application/xml'}

if __name__ == '__main__':
    app.run(debug=True)
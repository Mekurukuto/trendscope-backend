from flask import Flask, request, jsonify
from flask_cors import CORS
from pytrends.request import TrendReq
import pandas as pd

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return 'TrendScope API is running!'

@app.route('/trends', methods=['POST'])
def trends():
    try:
        data = request.get_json()
        keyword = data.get('keyword', '').strip()
        country = data.get('country', 'US')
        timeframe = data.get('timeframe', 'today 3-m')

        if not keyword:
            return jsonify({'error': 'No keyword provided'}), 400

        pytrends = TrendReq(hl='en-US', tz=360)
        pytrends.build_payload(
            [keyword],
            cat=0,
            timeframe=timeframe,
            geo=country if country != 'worldwide' else '',
            gprop=''
        )

        related = pytrends.related_queries()
        result = related.get(keyword, {})

        top_df = result.get('top')
        rising_df = result.get('rising')

        top = []
        if top_df is not None and not top_df.empty:
            for _, row in top_df.iterrows():
                top.append({
                    'query': str(row['query']),
                    'value': int(row['value'])
                })

        rising = []
        if rising_df is not None and not rising_df.empty:
            for _, row in rising_df.iterrows():
                val = row['value']
                if val >= 5000:
                    change = 'BREAKOUT'
                else:
                    change = f'+{int(val)}%'
                rising.append({
                    'query': str(row['query']),
                    'value': int(val),
                    'change': change
                })

        return jsonify({
            'keyword': keyword,
            'top': top,
            'rising': rising
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

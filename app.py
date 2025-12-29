"""
映画レコメンデーションシステム - Flaskサーバー
"""

from flask import Flask, render_template, jsonify, request
from recommender import get_all_movies, get_recommendations, get_top_rated_movies

app = Flask(__name__)


@app.route('/')
def index():
    """メインページを表示"""
    return render_template('index.html')


@app.route('/api/movies', methods=['GET'])
def api_movies():
    """映画一覧を取得"""
    movies = get_all_movies()
    return jsonify(movies)


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """
    レコメンデーションを取得
    
    リクエストボディ:
    {
        "movie_ids": [1, 2, 3]  # 選択された映画のID配列
    }
    
    レスポンス:
    {
        "recommendations": [
            {"id": 100, "title": "Movie Title"},
            ...
        ]
    }
    """
    data = request.get_json()
    movie_ids = data.get('movie_ids', [])
    
    # 空の値を除外
    movie_ids = [mid for mid in movie_ids if mid]
    
    if movie_ids:
        recommendations = get_recommendations(movie_ids)
    else:
        recommendations = get_top_rated_movies()
    
    return jsonify({'recommendations': recommendations})


if __name__ == '__main__':
    app.run(debug=True, port=5000)

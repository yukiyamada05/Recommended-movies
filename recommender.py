"""
映画レコメンデーションモジュール
コンテンツベースフィルタリング（ジャンル類似度）と
人気度ベースレコメンデーションを実装
"""

import csv
import os
from collections import defaultdict
import math

# CSVファイルのパス
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MOVIES_FILE = os.path.join(BASE_DIR, 'movies_100k.csv')
RATINGS_FILE = os.path.join(BASE_DIR, 'ratings_100k.csv')

# ジャンルのインデックス（movies_100k.csvの列順）
GENRE_COLUMNS = [
    'unknown', 'Action', 'Adventure', 'Animation', "Children's", 'Comedy',
    'Crime', 'Documentary', 'Drama', 'Fantasy', 'Film-Noir', 'Horror',
    'Musical', 'Mystery', 'Romance', 'Sci-Fi', 'Thriller', 'War', 'Western'
]


def load_movies():
    """映画データを読み込む"""
    movies = {}
    with open(MOVIES_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f, delimiter='|')
        header = next(reader)  # ヘッダーをスキップ
        for row in reader:
            if len(row) >= 23:  # movie_id, title, date, url + 19 genres = 23 minimum
                movie_id = int(row[0])
                movie_title = row[1]
                # ジャンルベクトル（19次元）- 列4から列22まで
                genres = [int(row[i]) for i in range(4, 23)]
                movies[movie_id] = {
                    'id': movie_id,
                    'title': movie_title,
                    'genres': genres
                }
    return movies


def load_ratings():
    """評価データを読み込む"""
    ratings = []
    with open(RATINGS_FILE, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)  # ヘッダーをスキップ
        for row in reader:
            if len(row) >= 3:
                user_id = int(row[0])
                movie_id = int(row[1])
                rating = float(row[2])
                ratings.append({
                    'user_id': user_id,
                    'movie_id': movie_id,
                    'rating': rating
                })
    return ratings


def calculate_movie_stats(ratings):
    """各映画の統計情報（平均評価、評価数）を計算"""
    movie_ratings = defaultdict(list)
    for r in ratings:
        movie_ratings[r['movie_id']].append(r['rating'])
    
    stats = {}
    for movie_id, rating_list in movie_ratings.items():
        stats[movie_id] = {
            'avg_rating': sum(rating_list) / len(rating_list),
            'count': len(rating_list)
        }
    return stats


def cosine_similarity(vec1, vec2):
    """コサイン類似度を計算"""
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    
    if norm1 == 0 or norm2 == 0:
        return 0
    return dot_product / (norm1 * norm2)


def get_combined_genre_vector(movie_ids, movies):
    """
    選択された映画群のジャンルベクトルを合成
    各ジャンルの出現回数を合算
    """
    combined = [0] * 19
    for movie_id in movie_ids:
        if movie_id in movies:
            genres = movies[movie_id]['genres']
            for i, g in enumerate(genres):
                combined[i] += g
    return combined


def get_recommendations(selected_movie_ids):
    """
    選択された映画に基づいてレコメンデーションを取得
    
    アルゴリズム:
    1. 選択映画のジャンルベクトルを合成
    2. 全映画とのコサイン類似度を計算
    3. 類似度と評価値を組み合わせてスコアリング
    4. 上位5件を返却
    """
    movies = load_movies()
    ratings = load_ratings()
    stats = calculate_movie_stats(ratings)
    
    # 選択映画のIDを整数に変換
    selected_ids = [int(mid) for mid in selected_movie_ids if mid]
    
    # 未選択の場合は高評価映画を返す
    if not selected_ids:
        return get_top_rated_movies()
    
    # 選択映画の合成ジャンルベクトル
    combined_genre = get_combined_genre_vector(selected_ids, movies)
    
    # 各映画のスコアを計算
    scores = []
    for movie_id, movie in movies.items():
        # 選択済み映画は除外
        if movie_id in selected_ids:
            continue
        
        # コサイン類似度
        similarity = cosine_similarity(combined_genre, movie['genres'])
        
        # 評価統計を取得
        movie_stat = stats.get(movie_id, {'avg_rating': 0, 'count': 0})
        avg_rating = movie_stat['avg_rating']
        count = movie_stat['count']
        
        # 評価数が少ない映画はスコアを下げる（最低10件）
        confidence = min(count / 10, 1.0)
        
        # 最終スコア = 類似度 * 0.6 + 正規化評価 * 0.4 * 信頼度
        normalized_rating = avg_rating / 5.0
        final_score = similarity * 0.6 + normalized_rating * 0.4 * confidence
        
        scores.append({
            'id': movie_id,
            'title': movie['title'],
            'score': final_score,
            'similarity': similarity,
            'avg_rating': avg_rating
        })
    
    # スコア順にソート
    scores.sort(key=lambda x: x['score'], reverse=True)
    
    # 上位5件を返却
    return [{'id': s['id'], 'title': s['title']} for s in scores[:5]]


def get_top_rated_movies():
    """
    未選択時: 高評価映画top5を取得
    
    アルゴリズム:
    1. 評価数10件以上の映画をフィルタリング
    2. 平均評価値でソート
    3. 上位5件を返却
    """
    movies = load_movies()
    ratings = load_ratings()
    stats = calculate_movie_stats(ratings)
    
    # 評価数10件以上の映画をフィルタリング
    qualified = []
    for movie_id, stat in stats.items():
        if stat['count'] >= 10 and movie_id in movies:
            qualified.append({
                'id': movie_id,
                'title': movies[movie_id]['title'],
                'avg_rating': stat['avg_rating'],
                'count': stat['count']
            })
    
    # 平均評価順にソート
    qualified.sort(key=lambda x: x['avg_rating'], reverse=True)
    
    # 上位5件を返却
    return [{'id': m['id'], 'title': m['title']} for m in qualified[:5]]


def get_all_movies():
    """全映画リストを取得（セレクトボックス用）"""
    movies = load_movies()
    movie_list = [{'id': m['id'], 'title': m['title']} for m in movies.values()]
    # タイトル順にソート
    movie_list.sort(key=lambda x: x['title'])
    return movie_list

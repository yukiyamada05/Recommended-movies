/**
 * 映画レコメンデーションシステム - フロントエンドロジック
 */

// DOM要素
const movie1Select = document.getElementById('movie1');
const movie2Select = document.getElementById('movie2');
const movie3Select = document.getElementById('movie3');
const recommendBtn = document.getElementById('recommendBtn');
const selectionSection = document.getElementById('selectionSection');
const resultsSection = document.getElementById('resultsSection');
const recommendationsList = document.getElementById('recommendationsList');
const backBtn = document.getElementById('backBtn');
const loadingOverlay = document.getElementById('loadingOverlay');
const infoMessage = document.getElementById('infoMessage');

/**
 * 映画一覧を取得してセレクトボックスに設定
 */
async function loadMovies() {
    try {
        const response = await fetch('/api/movies');
        const movies = await response.json();
        
        // 各セレクトボックスに映画を追加
        const selects = [movie1Select, movie2Select, movie3Select];
        selects.forEach(select => {
            movies.forEach(movie => {
                const option = document.createElement('option');
                option.value = movie.id;
                option.textContent = movie.title;
                select.appendChild(option);
            });
        });
    } catch (error) {
        console.error('映画一覧の取得に失敗しました:', error);
        alert('映画一覧の取得に失敗しました。ページを再読み込みしてください。');
    }
}

/**
 * レコメンデーションを取得
 */
async function getRecommendations() {
    // 選択された映画IDを収集
    const movieIds = [
        movie1Select.value,
        movie2Select.value,
        movie3Select.value
    ].filter(id => id !== '');  // 空の選択を除外

    // ローディング表示
    loadingOverlay.style.display = 'flex';

    try {
        const response = await fetch('/api/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ movie_ids: movieIds })
        });

        const data = await response.json();
        
        // 結果を表示
        displayRecommendations(data.recommendations, movieIds.length);
    } catch (error) {
        console.error('レコメンデーションの取得に失敗しました:', error);
        alert('レコメンデーションの取得に失敗しました。もう一度お試しください。');
    } finally {
        // ローディング非表示
        loadingOverlay.style.display = 'none';
    }
}

/**
 * レコメンデーション結果を表示
 * @param {Array} recommendations - 推薦映画リスト
 * @param {number} selectedCount - 選択された映画の数
 */
function displayRecommendations(recommendations, selectedCount) {
    // 情報メッセージを設定
    if (selectedCount === 0) {
        infoMessage.textContent = '映画が選択されていないため、総合評価の高い映画をおすすめしています。';
        infoMessage.style.display = 'block';
    } else {
        infoMessage.textContent = `選択した${selectedCount}つの映画の傾向に基づいて、おすすめ映画を表示しています。`;
        infoMessage.style.display = 'block';
    }

    // リストをクリア
    recommendationsList.innerHTML = '';

    // 各推薦映画を表示
    recommendations.forEach((movie, index) => {
        const item = document.createElement('div');
        item.className = 'recommendation-item';
        item.innerHTML = `
            <div class="recommendation-rank">${index + 1}</div>
            <div class="recommendation-title">${movie.title}</div>
        `;
        recommendationsList.appendChild(item);
    });

    // セクションを切り替え
    selectionSection.style.display = 'none';
    resultsSection.style.display = 'block';
}

/**
 * 映画選択画面に戻る
 */
function goBack() {
    resultsSection.style.display = 'none';
    selectionSection.style.display = 'block';
}

// イベントリスナー設定
recommendBtn.addEventListener('click', getRecommendations);
backBtn.addEventListener('click', goBack);

// 初期化
document.addEventListener('DOMContentLoaded', loadMovies);

const REVIEW = {
  stopWords: new Set(['i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'any', 'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too', 'very', 'can', 'will', 'just', 'should', 'now']),
  tokenize(text) {
    const tokens = text.toLowerCase().replace(/[^a-z\s]/g, ' ').split(/\s+/).filter(t => t.length > 1 && !this.stopWords.has(t));
    const unigrams = tokens;
    const bigrams = [];
    for (let i = 0; i < tokens.length - 1; i++) {
      bigrams.push(tokens[i] + ' ' + tokens[i + 1]);
    }
    return [...unigrams, ...bigrams];
  },
  softmax(arr) {
    const max = Math.max(...arr);
    const exps = arr.map(v => Math.exp(v - max));
    const sum = exps.reduce((a, b) => a + b, 0);
    return exps.map(v => v / sum);
  },
  predict(text) {
    const tokens = this.tokenize(text);
    const vocab = MODEL_DATA.vocab;
    const idf = MODEL_DATA.idf;
    const tfidf = new Float64Array(vocab.length);
    const tf = {};
    for (const t of tokens) {
      tf[t] = (tf[t] || 0) + 1;
    }
    const maxTf = Math.max(...Object.values(tf), 1);
    for (const [token, count] of Object.entries(tf)) {
      const idx = MODEL_DATA.vocab.indexOf(token);
      if (idx >= 0) {
        tfidf[idx] = (count / maxTf) * (typeof idf[idx] === 'number' ? idf[idx] : 1);
      }
    }
    const classes = MODEL_DATA.classes;
    const coef = MODEL_DATA.coef;
    const intercept = MODEL_DATA.intercept;
    const scores = [];
    for (let c = 0; c < classes.length; c++) {
      let s = intercept[c];
      for (let i = 0; i < vocab.length; i++) {
        s += tfidf[i] * coef[c][i];
      }
      scores.push(s);
    }
    const probs = this.softmax(scores);
    const maxIdx = probs.indexOf(Math.max(...probs));
    return {
      sentiment: classes[maxIdx],
      confidence: Math.round(probs[maxIdx] * 100),
      probabilities: probs,
      scores: scores
    };
  },
  getRating(sentiment) {
    if (sentiment === 'positive') return { min: 4, max: 5, label: '4-5 Stars' };
    if (sentiment === 'negative') return { min: 1, max: 2, label: '1-2 Stars' };
    return { min: 3, max: 3, label: '3 Stars' };
  },
  getColor(sentiment) {
    if (sentiment === 'positive') return '#3fb950';
    if (sentiment === 'negative') return '#f85149';
    return '#d29922';
  },
  getIcon(sentiment) {
    if (sentiment === 'positive') return '&#x1F44D;';
    if (sentiment === 'negative') return '&#x1F44E;';
    return '&#x1F937;';
  }
};

import numpy as np
import json, csv, os, re, random
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

random.seed(42)
np.random.seed(42)

positive_phrases = [
    'absolutely love this', 'highly recommend', 'great quality', 'excellent product',
    'very happy with', 'worth every penny', 'best purchase', 'amazing quality',
    'works perfectly', 'exceeded expectations', 'fantastic', 'love it',
    'perfect fit', 'great value', 'superb quality', 'impressed with',
    'fast delivery', 'excellent service', 'very satisfied', 'five stars',
    'outstanding', 'wonderful product', 'beautiful design', 'very durable',
    'easy to use', 'comfortable and stylish', 'great customer service',
    'excellent condition', 'very fast shipping', 'highly satisfied'
]
negative_phrases = [
    'terrible quality', 'waste of money', 'very disappointed', 'does not work',
    'poor quality', 'broke after', 'not worth', 'useless product',
    'horrible experience', 'regret buying', 'very poor', 'cheap material',
    'stopped working', 'defective product', 'worst purchase', 'awful',
    'not as described', 'very dissatisfied', 'returning this', 'terrible customer service',
    'falling apart', 'damaged upon arrival', 'very flimsy', 'does not fit',
    'poorly made', 'completely useless', 'waste of time and money',
    'very disappointing quality', 'would not recommend', 'frustrating experience'
]
neutral_phrases = [
    'it is okay', 'average product', 'does the job', 'nothing special',
    'decent quality', 'not bad', 'works fine', 'middle of the road',
    'acceptable', 'reasonable for the price', 'ok for now', 'serves its purpose',
    'mixed feelings', 'neither good nor bad', 'just alright', 'fair quality',
    'standard product', 'as expected', 'gets the job done', 'mediocre at best'
]

product_types = ['smartphone case', 'wireless headphones', 'cotton t-shirt', 'blender', 'bookshelf',
    'running shoes', 'coffee maker', 'yoga mat', 'backpack', 'desk lamp',
    'watch band', 'phone charger', 'throw blanket', 'kitchen knife set', 'water bottle']

brands = ['TechPro', 'HomeEssentials', 'StylePlus', 'NatureFit', 'UrbanGear',
    'EliteHome', 'SmartChoice', 'ComfortZone', 'PowerBrand', 'BasicLine']

def generate_review(rating):
    if rating >= 4:
        phrases = positive_phrases
        intensifiers = [' ', ' very ', ' really ', ' extremely ', ' absolutely ', ' totally ']
        connectors = ['and', 'also', 'plus', 'additionally', 'moreover']
    elif rating <= 2:
        phrases = negative_phrases
        intensifiers = [' ', ' very ', ' really ', ' extremely ', ' totally ', ' incredibly ']
        connectors = ['and', 'also', 'unfortunately', 'furthermore']
    else:
        phrases = neutral_phrases
        intensifiers = [' ', ' fairly ', ' somewhat ', ' pretty ', ' ']
        connectors = ['and', 'but', 'however', 'though']

    product = random.choice(product_types)
    brand = random.choice(brands)
    n = random.randint(2, 4)
    selected = random.sample(phrases, min(n, len(phrases)))
    review = f"I bought this {product} from {brand}. "
    for i, phrase in enumerate(selected):
        if i > 0:
            review += f" {random.choice(connectors)}"
        review += f"{random.choice(intensifiers)}{phrase}"
    review += "."
    if rating >= 4 and random.random() < 0.4:
        review += f" Would definitely buy from {brand} again!"
    if rating <= 2 and random.random() < 0.3:
        review += " Save your money."
    if rating == 3 and random.random() < 0.2:
        review += " It's fine for the price I guess."
    return review, rating

def get_sentiment(rating):
    if rating >= 4: return 'positive'
    if rating <= 2: return 'negative'
    return 'neutral'

print("Generating synthetic product reviews...")
reviews_data = []
num_per_rating = {1: 300, 2: 400, 3: 600, 4: 800, 5: 900}

os.makedirs('data', exist_ok=True)
with open('data/reviews.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['review_id', 'product', 'brand', 'rating', 'sentiment', 'review_text'])
    rid = 0
    for rating in range(1, 6):
        for _ in range(num_per_rating[rating]):
            text, r = generate_review(rating)
            reviews_data.append((text, r))
            w.writerow([f'R{rid}', random.choice(product_types), random.choice(brands), r, get_sentiment(r), text])
            rid += 1

print(f"Generated {len(reviews_data)} reviews")

texts = [r[0] for r in reviews_data]
ratings = [r[1] for r in reviews_data]
sentiments = [get_sentiment(r) for r in ratings]

X_train, X_test, y_train, y_test = train_test_split(texts, sentiments, test_size=0.2, random_state=42, stratify=sentiments)

print("Training TF-IDF vectorizer...")
vectorizer = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), stop_words='english')
X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")

print("Training Logistic Regression...")
clf = LogisticRegression(max_iter=200, C=1.0, random_state=42)
clf.fit(X_train_vec, y_train)

y_pred = clf.predict(X_test_vec)
acc = accuracy_score(y_test, y_pred)
print(f"\nTest Accuracy: {acc:.4f}")
print(classification_report(y_test, y_pred, digits=4))

vocab = {word: int(idx) for word, idx in vectorizer.vocabulary_.items()}
idf = vectorizer.idf_.tolist()
vocab_list = [None] * len(vocab)
for word, idx in vocab.items():
    vocab_list[idx] = word

model_data = {
    "vocab": vocab_list,
    "idf": idf,
    "classes": clf.classes_.tolist(),
    "coef": clf.coef_.tolist(),
    "intercept": clf.intercept_.tolist(),
    "test_accuracy": round(float(acc), 4),
    "max_features": 3000
}

with open('js/model_data.js', 'w') as f:
    f.write(f"const MODEL_DATA = {json.dumps(model_data)};\n")

print(f"\nModel exported to js/model_data.js")
print(f"Classes: {clf.classes_.tolist()}")
print(f"Vocabulary: {len(vocab_list)} terms")

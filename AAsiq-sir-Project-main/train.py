#!/usr/bin/env python3
"""
Veritas ML Training Script
Trains fake news detection models on Sri Lankan COVID-19 dataset
"""

import pandas as pd
import numpy as np
import re
import string
import joblib
import json
import os
import argparse
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline

# ============================================================
# CONFIG
# ============================================================
STOP_WORDS = set([
    'i','me','my','myself','we','our','ours','ourselves','you','your','yours',
    'yourself','yourselves','he','him','his','himself','she','her','hers','herself',
    'it','its','itself','they','them','their','theirs','themselves','what','which',
    'who','whom','this','that','these','those','am','is','are','was','were','be',
    'been','being','have','has','had','having','do','does','did','doing','a','an',
    'the','and','but','if','or','because','as','until','while','of','at','by','for',
    'with','about','against','between','into','through','during','before','after',
    'above','below','to','from','up','down','in','out','on','off','over','under',
    'again','further','then','once','here','there','when','where','why','how','all',
    'both','each','few','more','most','other','some','such','no','nor','not','only',
    'own','same','so','than','too','very','s','t','can','will','just','don','should',
    'now','d','ll','m','o','re','ve','y','ain','aren','couldn','didn','doesn','hadn',
    'hasn','haven','isn','ma','mightn','mustn','needn','shan','shouldn','wasn','weren',
    'won','wouldn'
])

# ============================================================
# TEXT CLEANING
# ============================================================
def clean_text(text):
    """Full text preprocessing pipeline"""
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+', '', text)          # Remove URLs
    text = re.sub(r'<.*?>', '', text)                      # Remove HTML tags
    text = re.sub(r'\d+', '', text)                        # Remove numbers
    text = text.translate(str.maketrans('', '', string.punctuation))  # Remove punctuation
    text = re.sub(r'\s+', ' ', text).strip()               # Normalize whitespace
    tokens = [t for t in text.split() if t not in STOP_WORDS and len(t) > 2]
    return ' '.join(tokens)

# ============================================================
# MAIN TRAINING
# ============================================================
def train(data_path, output_dir='./models', verbose=True):
    os.makedirs(output_dir, exist_ok=True)

    def log(msg):
        if verbose: print(msg)

    log("\n" + "="*60)
    log("  VERITAS FAKE NEWS DETECTION - ML TRAINING")
    log("  Sri Lanka COVID-19 Healthcare Misinformation")
    log("="*60)

    # ─── LOAD ───
    log("\n[1/6] Loading dataset...")
    df = pd.read_excel(data_path) if data_path.endswith('.xlsx') else pd.read_csv(data_path)
    log(f"  Shape: {df.shape}")

    # Drop unnamed index if present
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]

    # ─── CLEAN ───
    log("\n[2/6] Preprocessing...")
    df['title'] = df['title'].fillna('')
    df['text'] = df['text'].fillna('')
    before = len(df)
    df = df.drop_duplicates(subset=['text'])
    log(f"  Removed {before - len(df)} duplicate rows → {len(df)} remaining")

    # Combine title + text
    df['combined'] = df['title'] + ' ' + df['text']
    df['cleaned'] = df['combined'].apply(clean_text)

    log(f"  Label distribution:\n{df['label'].value_counts().to_string()}")
    log(f"  Subcategories:\n{df['subcategory'].value_counts().to_string()}")

    # ─── SPLIT ───
    log("\n[3/6] Splitting data (80/20 stratified)...")
    X = df['cleaned']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    log(f"  Train: {len(X_train)}, Test: {len(X_test)}")

    # ─── MODELS ───
    log("\n[4/6] Training models...")
    models = {
        'Naive Bayes': Pipeline([
            ('tfidf', TfidfVectorizer(max_features=10000, ngram_range=(1, 2), sublinear_tf=True)),
            ('clf', MultinomialNB(alpha=0.1))
        ]),
        'Logistic Regression': Pipeline([
            ('tfidf', TfidfVectorizer(max_features=10000, ngram_range=(1, 2), sublinear_tf=True)),
            ('clf', LogisticRegression(max_iter=1000, C=1.0, random_state=42, class_weight='balanced'))
        ]),
        'SVM': Pipeline([
            ('tfidf', TfidfVectorizer(max_features=10000, ngram_range=(1, 2), sublinear_tf=True)),
            ('clf', LinearSVC(max_iter=2000, C=1.0, random_state=42, class_weight='balanced'))
        ]),
        'Random Forest': Pipeline([
            ('tfidf', TfidfVectorizer(max_features=5000, ngram_range=(1, 2), sublinear_tf=True)),
            ('clf', RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1, class_weight='balanced'))
        ])
    }

    results = {}
    trained = {}

    for name, pipeline in models.items():
        log(f"\n  Training {name}...")
        try:
            pipeline.fit(X_train, y_train)
            y_pred = pipeline.predict(X_test)

            acc  = accuracy_score(y_test, y_pred)
            prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
            rec  = recall_score(y_test, y_pred, average='weighted', zero_division=0)
            f1   = f1_score(y_test, y_pred, average='weighted', zero_division=0)

            results[name] = {
                'accuracy': round(acc * 100, 2),
                'precision': round(prec * 100, 2),
                'recall': round(rec * 100, 2),
                'f1_score': round(f1 * 100, 2)
            }
            trained[name] = pipeline
            log(f"    Accuracy={acc:.4f} | Precision={prec:.4f} | Recall={rec:.4f} | F1={f1:.4f}")
        except Exception as e:
            log(f"    ERROR: {str(e)} - Skipping {name}")
            results[name] = {
                'accuracy': 0,
                'precision': 0,
                'recall': 0,
                'f1_score': 0,
                'error': str(e)
            }

    # ─── COMPARE ───
    log("\n[5/6] Model comparison:")
    log(f"{'Model':<22} {'Acc':>7} {'Prec':>7} {'Rec':>7} {'F1':>7}")
    log("-" * 50)
    for name, r in results.items():
        log(f"  {name:<20} {r['accuracy']:>6}% {r['precision']:>6}% {r['recall']:>6}% {r['f1_score']:>6}%")

    best_name = max(results, key=lambda k: results[k]['f1_score'])
    log(f"\n  ★ Best Model: {best_name} (F1: {results[best_name]['f1_score']}%)")

    # ─── SAVE ───
    log(f"\n[6/6] Saving model to {output_dir}/...")
    joblib.dump(trained[best_name], f'{output_dir}/best_model.pkl')

    metadata = {
        'best_model': best_name,
        'model_results': results,
        'label_map': {'0': 'FAKE', '1': 'REAL'},
        'subcategory_map': {'false news': 'FAKE', 'partially false': 'PARTIALLY TRUE', 'true': 'REAL'},
        'dataset_stats': {
            'total_rows': int(len(df)),
            'train_size': int(len(X_train)),
            'test_size': int(len(X_test)),
            'fake_count': int((y == 0).sum()),
            'real_count': int((y == 1).sum())
        },
        'features': {
            'vectorizer': 'TF-IDF',
            'max_features': 10000,
            'ngram_range': '(1, 2)',
            'sublinear_tf': True
        }
    }
    with open(f'{output_dir}/metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    log(f"\n  ✅ best_model.pkl saved")
    log(f"  ✅ metadata.json saved")
    log("\n" + "="*60)
    log("  TRAINING COMPLETE")
    log("="*60 + "\n")

    return trained[best_name], metadata

# ============================================================
# PREDICT
# ============================================================
def predict(text, model_path='./models/best_model.pkl'):
    """Single prediction with loaded model"""
    model = joblib.load(model_path)
    cleaned = clean_text(text)
    pred = model.predict([cleaned])[0]
    
    try:
        proba = model.predict_proba([cleaned])[0]
        confidence = float(max(proba)) * 100
    except:
        confidence = 75.0

    return {
        'prediction': int(pred),
        'label': 'REAL' if pred == 1 else 'FAKE',
        'confidence': round(confidence, 2),
        'cleaned_text': cleaned
    }

# ============================================================
# CLI
# ============================================================
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Veritas ML Trainer')
    parser.add_argument('--data', default='./data/fake_new_dataset.xlsx', help='Path to dataset')
    parser.add_argument('--output', default='./models', help='Output directory')
    parser.add_argument('--predict', type=str, help='Predict on text (uses saved model)')
    args = parser.parse_args()

    if args.predict:
        result = predict(args.predict)
        print(json.dumps(result, indent=2))
    else:
        train(args.data, args.output)

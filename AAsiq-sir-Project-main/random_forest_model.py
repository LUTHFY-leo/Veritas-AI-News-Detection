#!/usr/bin/env python3
"""
Random Forest Model for Fake News Detection
Complete implementation for training, prediction, and evaluation
"""

import pandas as pd
import numpy as np
import re
import string
import joblib
import json
import os
from typing import Dict, List, Tuple, Optional

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline


# ============================================================
# CONFIGURATION
# ============================================================
STOP_WORDS = set([
    'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', 'yours',
    'yourself', 'yourselves', 'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself',
    'it', 'its', 'itself', 'they', 'them', 'their', 'theirs', 'themselves', 'what', 'which',
    'who', 'whom', 'this', 'that', 'these', 'those', 'am', 'is', 'are', 'was', 'were', 'be',
    'been', 'being', 'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing', 'a', 'an',
    'the', 'and', 'but', 'if', 'or', 'because', 'as', 'until', 'while', 'of', 'at', 'by', 'for',
    'with', 'about', 'against', 'between', 'into', 'through', 'during', 'before', 'after',
    'above', 'below', 'to', 'from', 'up', 'down', 'in', 'out', 'on', 'off', 'over', 'under',
    'again', 'further', 'then', 'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all',
    'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not', 'only',
    'own', 'same', 'so', 'than', 'too', 'very', 's', 't', 'can', 'will', 'just', 'don', 'should',
    'now', 'd', 'll', 'm', 'o', 're', 've', 'y', 'ain', 'aren', 'couldn', 'didn', 'doesn', 'hadn',
    'hasn', 'haven', 'isn', 'ma', 'mightn', 'mustn', 'needn', 'shan', 'shouldn', 'wasn', 'weren',
    'won', 'wouldn'
])


# ============================================================
# TEXT PREPROCESSING
# ============================================================
def clean_text(text: str) -> str:
    """
    Complete text preprocessing pipeline
    
    Args:
        text: Raw text string
        
    Returns:
        Cleaned text string
    """
    text = str(text).lower()
    text = re.sub(r'http\S+|www\S+', '', text)          # Remove URLs
    text = re.sub(r'<.*?>', '', text)                      # Remove HTML tags
    text = re.sub(r'\d+', '', text)                        # Remove numbers
    text = text.translate(str.maketrans('', '', string.punctuation))  # Remove punctuation
    text = re.sub(r'\s+', ' ', text).strip()               # Normalize whitespace
    tokens = [t for t in text.split() if t not in STOP_WORDS and len(t) > 2]
    return ' '.join(tokens)


# ============================================================
# RANDOM FOREST MODEL CLASS
# ============================================================
class RandomForestFakeNewsDetector:
    """
    Random Forest classifier for fake news detection
    """
    
    def __init__(self, 
                 n_estimators: int = 100,
                 max_features: int = 5000,
                 ngram_range: Tuple[int, int] = (1, 2),
                 random_state: int = 42,
                 n_jobs: int = -1,
                 class_weight: str = 'balanced'):
        """
        Initialize Random Forest model
        
        Args:
            n_estimators: Number of trees in the forest
            max_features: Maximum number of features for TF-IDF
            ngram_range: N-gram range for TF-IDF
            random_state: Random seed for reproducibility
            n_jobs: Number of parallel jobs (-1 for all cores)
            class_weight: Class weight strategy
        """
        self.n_estimators = n_estimators
        self.max_features = max_features
        self.ngram_range = ngram_range
        self.random_state = random_state
        self.n_jobs = n_jobs
        self.class_weight = class_weight
        
        # Create pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                max_features=max_features,
                ngram_range=ngram_range,
                sublinear_tf=True
            )),
            ('clf', RandomForestClassifier(
                n_estimators=n_estimators,
                random_state=random_state,
                n_jobs=n_jobs,
                class_weight=class_weight
            ))
        ])
        
        self.is_trained = False
        self.metadata = {}
    
    def train(self, X_train: List[str], y_train: List[int]) -> Dict:
        """
        Train the Random Forest model
        
        Args:
            X_train: List of training texts
            y_train: List of training labels (0=FAKE, 1=REAL)
            
        Returns:
            Training metadata dictionary
        """
        print(f"\n{'='*60}")
        print(f"Training Random Forest Model")
        print(f"{'='*60}")
        print(f"  n_estimators: {self.n_estimators}")
        print(f"  max_features: {self.max_features}")
        print(f"  ngram_range: {self.ngram_range}")
        print(f"  Training samples: {len(X_train)}")
        
        # Clean training data
        X_train_cleaned = [clean_text(text) for text in X_train]
        
        # Train model
        self.pipeline.fit(X_train_cleaned, y_train)
        self.is_trained = True
        
        # Store metadata
        self.metadata = {
            'model_type': 'Random Forest',
            'n_estimators': self.n_estimators,
            'max_features': self.max_features,
            'ngram_range': self.ngram_range,
            'random_state': self.random_state,
            'class_weight': self.class_weight,
            'training_samples': len(X_train),
            'label_map': {'0': 'FAKE', '1': 'REAL'}
        }
        
        print(f"\n✅ Training Complete")
        return self.metadata
    
    def predict(self, text: str) -> Dict:
        """
        Predict single text sample
        
        Args:
            text: Input text string
            
        Returns:
            Prediction dictionary with label and confidence
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        cleaned = clean_text(text)
        pred = self.pipeline.predict([cleaned])[0]
        
        try:
            proba = self.pipeline.predict_proba([cleaned])[0]
            confidence = float(max(proba)) * 100
        except:
            confidence = 75.0
        
        return {
            'prediction': int(pred),
            'label': 'REAL' if pred == 1 else 'FAKE',
            'confidence': round(confidence, 2),
            'cleaned_text': cleaned
        }
    
    def predict_batch(self, texts: List[str]) -> List[Dict]:
        """
        Predict multiple text samples
        
        Args:
            texts: List of input text strings
            
        Returns:
            List of prediction dictionaries
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before prediction")
        
        cleaned_texts = [clean_text(text) for text in texts]
        predictions = self.pipeline.predict(cleaned_texts)
        
        try:
            probas = self.pipeline.predict_proba(cleaned_texts)
            confidences = [float(max(p)) * 100 for p in probas]
        except:
            confidences = [75.0] * len(texts)
        
        results = []
        for pred, conf, cleaned in zip(predictions, confidences, cleaned_texts):
            results.append({
                'prediction': int(pred),
                'label': 'REAL' if pred == 1 else 'FAKE',
                'confidence': round(conf, 2),
                'cleaned_text': cleaned
            })
        
        return results
    
    def evaluate(self, X_test: List[str], y_test: List[int]) -> Dict:
        """
        Evaluate model on test data
        
        Args:
            X_test: List of test texts
            y_test: List of test labels
            
        Returns:
            Evaluation metrics dictionary
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation")
        
        X_test_cleaned = [clean_text(text) for text in X_test]
        y_pred = self.pipeline.predict(X_test_cleaned)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
        rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        
        metrics = {
            'accuracy': round(acc * 100, 2),
            'precision': round(prec * 100, 2),
            'recall': round(rec * 100, 2),
            'f1_score': round(f1 * 100, 2)
        }
        
        print(f"\n{'='*60}")
        print(f"Evaluation Results")
        print(f"{'='*60}")
        print(f"  Accuracy:  {metrics['accuracy']}%")
        print(f"  Precision: {metrics['precision']}%")
        print(f"  Recall:    {metrics['recall']}%")
        print(f"  F1 Score:  {metrics['f1_score']}%")
        
        return metrics
    
    def save(self, filepath: str = './models/random_forest_model.pkl'):
        """
        Save trained model to file
        
        Args:
            filepath: Path to save the model
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        save_data = {
            'pipeline': self.pipeline,
            'metadata': self.metadata,
            'is_trained': self.is_trained
        }
        
        joblib.dump(save_data, filepath)
        print(f"\n✅ Model saved to {filepath}")
    
    def load(self, filepath: str = './models/random_forest_model.pkl'):
        """
        Load trained model from file
        
        Args:
            filepath: Path to load the model from
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        save_data = joblib.load(filepath)
        self.pipeline = save_data['pipeline']
        self.metadata = save_data['metadata']
        self.is_trained = save_data['is_trained']
        
        print(f"\n✅ Model loaded from {filepath}")
        print(f"  Model: {self.metadata.get('model_type', 'Unknown')}")
        print(f"  Training samples: {self.metadata.get('training_samples', 'Unknown')}")
    
    def get_feature_importance(self, top_n: int = 20) -> List[Tuple[str, float]]:
        """
        Get most important features from the model
        
        Args:
            top_n: Number of top features to return
            
        Returns:
            List of (feature, importance) tuples
        """
        if not self.is_trained:
            raise ValueError("Model must be trained before getting feature importance")
        
        # Get feature names from TF-IDF vectorizer
        feature_names = self.pipeline.named_steps['tfidf'].get_feature_names_out()
        
        # Get feature importances from Random Forest
        importances = self.pipeline.named_steps['clf'].feature_importances_
        
        # Create list of (feature, importance) tuples
        feature_importance = list(zip(feature_names, importances))
        
        # Sort by importance and return top N
        feature_importance.sort(key=lambda x: x[1], reverse=True)
        
        return feature_importance[:top_n]


# ============================================================
# TRAINING FUNCTION
# ============================================================
def train_from_dataset(data_path: str, 
                       output_dir: str = './models',
                       test_size: float = 0.2) -> Tuple[RandomForestFakeNewsDetector, Dict]:
    """
    Train Random Forest model from dataset file
    
    Args:
        data_path: Path to dataset (CSV or Excel)
        output_dir: Directory to save trained model
        test_size: Proportion of data for testing
        
    Returns:
        Tuple of (trained model, evaluation metrics)
    """
    # Load dataset
    print(f"\nLoading dataset from {data_path}...")
    df = pd.read_excel(data_path) if data_path.endswith('.xlsx') else pd.read_csv(data_path)
    print(f"Dataset shape: {df.shape}")
    
    # Drop unnamed columns
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    
    # Clean data
    df['title'] = df['title'].fillna('')
    df['text'] = df['text'].fillna('')
    df = df.drop_duplicates(subset=['text'])
    
    # Combine title and text
    df['combined'] = df['title'] + ' ' + df['text']
    df['cleaned'] = df['combined'].apply(clean_text)
    
    print(f"Label distribution:\n{df['label'].value_counts()}")
    
    # Split data
    X = df['cleaned']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    
    print(f"Train size: {len(X_train)}, Test size: {len(X_test)}")
    
    # Initialize and train model
    model = RandomForestFakeNewsDetector(
        n_estimators=100,
        max_features=5000,
        ngram_range=(1, 2),
        random_state=42,
        n_jobs=-1,
        class_weight='balanced'
    )
    
    model.train(X_train.tolist(), y_train.tolist())
    
    # Evaluate
    metrics = model.evaluate(X_test.tolist(), y_test.tolist())
    
    # Save model
    model.save(f'{output_dir}/random_forest_model.pkl')
    
    # Save metadata
    metadata = {
        'model': model.metadata,
        'evaluation': metrics,
        'dataset_stats': {
            'total_samples': len(df),
            'train_samples': len(X_train),
            'test_samples': len(X_test),
            'fake_count': int((y == 0).sum()),
            'real_count': int((y == 1).sum())
        }
    }
    
    with open(f'{output_dir}/random_forest_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    return model, metrics


# ============================================================
# PREDICTION FUNCTION
# ============================================================
def predict_text(text: str, 
                 model_path: str = './models/random_forest_model.pkl') -> Dict:
    """
    Predict single text using saved model
    
    Args:
        text: Input text string
        model_path: Path to saved model
        
    Returns:
        Prediction dictionary
    """
    model = RandomForestFakeNewsDetector()
    model.load(model_path)
    return model.predict(text)


# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Random Forest Fake News Detector')
    parser.add_argument('--train', type=str, help='Path to training dataset')
    parser.add_argument('--predict', type=str, help='Text to predict')
    parser.add_argument('--model', type=str, default='./models/random_forest_model.pkl', help='Path to model file')
    parser.add_argument('--output', type=str, default='./models', help='Output directory')
    
    args = parser.parse_args()
    
    if args.train:
        # Train mode
        model, metrics = train_from_dataset(args.train, args.output)
        print(f"\n{'='*60}")
        print(f"Training Complete!")
        print(f"Accuracy: {metrics['accuracy']}%")
        print(f"{'='*60}")
    
    elif args.predict:
        # Prediction mode
        result = predict_text(args.predict, args.model)
        print(json.dumps(result, indent=2))
    
    else:
        print("Please specify --train <dataset> or --predict <text>")

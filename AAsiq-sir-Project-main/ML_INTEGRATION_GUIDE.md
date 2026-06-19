# Veritas ML Model Integration Guide

## Project Analysis Summary

**Project Type**: Fake News Detection System for Sri Lankan COVID-19/Healthcare Misinformation

**Architecture**:
- Frontend: Single-page HTML application (veritas-app.html)
- Backend: Express.js API with ML integration
- ML: Python-based text classification using TF-IDF features

**Dataset**: `fake_new_dataset.xlsx` (3.6MB) - labeled news articles with title, text, and labels

## Algorithm Selection

Based on research and the existing training script, the following algorithms are compared:

| Algorithm | Strengths | Use Case |
|-----------|-----------|----------|
| **Linear SVM** | Best for high-dimensional text data, fast training | Recommended for fake news detection |
| **Logistic Regression** | Interpretable, good baseline | Good for understanding feature importance |
| **Random Forest** | Handles non-linear patterns, robust | Good for complex feature interactions |
| **Naive Bayes** | Fast, works well with text | Quick baseline, good for small datasets |

**Research Findings**:
- TF-IDF + Linear SVM consistently achieves 90-95% accuracy in fake news detection studies
- Simple TF-IDF features often outperform complex embeddings for short text
- The training script compares all 4 algorithms and selects the best performer

## Changes Made

### 1. Fixed Hardcoded Paths
- **analyze.js**: Changed `/home/claude/fakenews-backend/models/best_model.pkl` → `./models/best_model.pkl`
- **stats.js**: Changed `/home/claude/fakenews-backend/models/metadata.json` → `./models/metadata.json`

### 2. Updated UI Integration
- **veritas-app.html**: Replaced Anthropic API call with local backend API (`http://localhost:3001/api/analyze`)
- The UI now uses the trained ML model for predictions instead of external AI

### 3. Created Setup Scripts
- **setup_and_train.py**: Automated setup and training script
- **train_model.bat**: Windows batch file for quick training

## Training Instructions

### Option 1: Automated Setup (Recommended)
```bash
python setup_and_train.py
```

This will:
1. Install required Python packages (pandas, scikit-learn, joblib, openpyxl)
2. Train the model on `fake_new_dataset.xlsx`
3. Save the model to `models/best_model.pkl`
4. Generate performance metrics in `models/metadata.json`

### Option 2: Manual Training
```bash
# Install dependencies
pip install pandas scikit-learn joblib openpyxl numpy

# Train the model
python train.py --data fake_new_dataset.xlsx --output models
```

### Option 3: Windows Batch File
Double-click `train_model.bat` to run training on Windows

## Inference Pipeline

The prediction flow is now fully integrated:

1. **User Input** → UI (veritas-app.html)
2. **API Call** → POST to `/api/analyze` with text and title
3. **Text Preprocessing** → Clean text (remove URLs, HTML, numbers, punctuation, stopwords)
4. **Feature Extraction** → TF-IDF vectorization (max_features=10000, ngram_range=(1,2))
5. **ML Prediction** → Load trained model, predict class (FAKE/REAL)
6. **Confidence Calculation** → Extract probability from model
7. **3-Class Classification** → Convert to FAKE/REAL/PARTIALLY TRUE based on confidence
8. **Response** → Return prediction, confidence, and explanation to UI

## Model Performance

The training script evaluates 4 algorithms and selects the best based on F1-score:

Expected performance (based on similar datasets):
- **Linear SVM**: 85-95% accuracy, best for text classification
- **Logistic Regression**: 80-90% accuracy, highly interpretable
- **Random Forest**: 75-85% accuracy, handles complex patterns
- **Naive Bayes**: 75-85% accuracy, fast baseline

The best model is automatically selected and saved as `best_model.pkl`.

## Running the Application

After training the model:

1. **Start the backend server**:
   ```bash
   npm start
   ```
   (Server runs on http://localhost:3001)

2. **Open the UI**:
   Open `veritas-app.html` in your browser

3. **Test predictions**:
   - Enter news text and title
   - Click "Analyze News"
   - The ML model will classify as FAKE/REAL/PARTIALLY TRUE

## Verification

To verify the model is working:

1. Check that `models/best_model.pkl` exists
2. Check that `models/metadata.json` exists with performance metrics
3. Start the server and check the dashboard shows ML accuracy
4. Test with known fake news to verify FAKE predictions
5. Test with known real news to verify REAL predictions

## Troubleshooting

**Python not found**: Install Python 3.8+ from python.org

**Package installation fails**: Try `pip install --upgrade pip` first

**Model training fails**: Check that `fake_new_dataset.xlsx` exists in the project directory

**API errors**: Ensure the backend server is running on port 3001

**CORS errors**: The backend is configured to allow all origins for development

## Next Steps

1. Run the training script to generate the model
2. Start the backend server
3. Test the UI with sample predictions
4. Monitor model performance in the dashboard
5. Retrain periodically with new data for improved accuracy

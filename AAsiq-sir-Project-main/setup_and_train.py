#!/usr/bin/env python3
"""
Complete ML Training and Setup Script for Veritas Fake News Detection
This script will:
1. Install required Python packages
2. Train the ML model on the dataset
3. Save the model and metadata
"""

import subprocess
import sys
import os

def install_packages():
    """Install required Python packages"""
    print("="*60)
    print("Installing required Python packages...")
    print("="*60)
    packages = [
        'pandas',
        'openpyxl',  # for Excel files
        'scikit-learn',
        'joblib',
        'numpy'
    ]
    for package in packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    print("✅ All packages installed successfully\n")

def train_model():
    """Run the training script"""
    print("="*60)
    print("Training ML Model on fake_new_dataset.xlsx...")
    print("="*60)
    subprocess.check_call([sys.executable, 'train.py', '--data', 'fake_new_dataset.xlsx', '--output', 'models'])
    print("✅ Model training completed successfully\n")

def verify_output():
    """Verify model files were created"""
    print("="*60)
    print("Verifying model files...")
    print("="*60)
    if os.path.exists('./models/best_model.pkl'):
        print("✅ best_model.pkl created")
    else:
        print("❌ best_model.pkl not found")
        return False
    
    if os.path.exists('./models/metadata.json'):
        print("✅ metadata.json created")
        with open('./models/metadata.json', 'r') as f:
            import json
            meta = json.load(f)
            print(f"\nModel Performance Summary:")
            print(f"Best Model: {meta['best_model']}")
            print(f"\nResults:")
            for model, metrics in meta['model_results'].items():
                print(f"  {model}: Accuracy={metrics['accuracy']}%, F1={metrics['f1_score']}%")
    else:
        print("❌ metadata.json not found")
        return False
    
    print("\n✅ All model files verified successfully\n")
    return True

if __name__ == '__main__':
    try:
        install_packages()
        train_model()
        if verify_output():
            print("="*60)
            print("SETUP COMPLETE!")
            print("="*60)
            print("\nNext steps:")
            print("1. Start the backend server: npm start")
            print("2. Open veritas-app.html in your browser")
            print("3. The ML model will now be used for predictions")
    except Exception as e:
        print(f"\n❌ Error during setup: {e}")
        sys.exit(1)

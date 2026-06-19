@echo off
echo Starting ML Training...
python train.py --data fake_new_dataset.xlsx --output models
echo Training complete!
pause

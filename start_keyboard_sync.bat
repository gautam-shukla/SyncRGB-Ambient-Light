@echo off
python "%~dp0keyboard_sync.py" --fps 40 --smoothing 0.15 --threshold 1 %*
pause

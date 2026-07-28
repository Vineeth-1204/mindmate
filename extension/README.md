# MindMate Chrome Extension Setup Guide

This folder contains the **Manifest V3 Chrome Extension** for the **Emotion-Aware AI Well-Being Assistant**.

## How to Load the Extension in Google Chrome

1. Open **Google Chrome** and navigate to `chrome://extensions`.
2. Enable **Developer mode** using the toggle switch in the top-right corner.
3. Click the **Load unpacked** button in the top-left corner.
4. Select this `extension/` directory (`d:\Projects\mindmate\extension`).
5. Pin the **MindMate** extension icon to your Chrome toolbar.
6. Click the MindMate extension icon to open the **Side Panel Dashboard**.

## Prerequisites
Make sure the Python backend server is running locally at `http://127.0.0.1:5000`:
```bash
python backend/app.py
```

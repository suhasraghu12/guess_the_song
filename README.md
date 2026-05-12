# 🎧 iTunes Song Guesser

An interactive web application built with Streamlit where you listen to a short snippet of a popular song from iTunes and try to guess its title. 

## Features
- **iTunes API Integration**: Fetches random popular songs and plays their preview audio clips without requiring any API keys.
- **Fuzzy Matching Answer Evaluation**: Uses `fuzzywuzzy` so your guess doesn't have to be perfectly spelled.
- **Score Tracking**: Keeps track of your correct guesses out of total attempts.
- **Language Selection**: Pick from various languages including English, Hindi, Tamil, Telugu, Kannada, and Malayalam.
- **Beautiful UI**: Enjoy a sleek, modern interface with glassmorphism and custom styling.

## Setup Instructions

1. **Install Dependencies**
   Run the following command to install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the App**
   Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```

3. **Play!**
   - Open the web address shown in the terminal (usually `http://localhost:8501`).
   - Select your preferred language from the sidebar.
   - Click "Play a Song!" and start guessing!

## Future Enhancements
- Local file parsing using `pydub` (currently disabled in favor of scalable API approach).
- Difficulty settings (e.g., controlling how long the audio clip plays).
- More genre and regional language selections!

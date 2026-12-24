# Read and Recall

Photograph a book page, explain it back, and get reminded of what you missed.
Built for the Sarvam Year-End Hackathon (Read More Books).

## Run
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env           # Windows: copy .env.example .env
    # put your Sarvam API key in .env
    streamlit run app.py

## Status
- [x] Page OCR with Sarvam Vision
- [ ] Explain-back and feedback
- [ ] Voice input and output
- [ ] Spaced review

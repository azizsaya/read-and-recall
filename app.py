import streamlit as st

from ocr import read_page

LANGUAGES = {"English": "en-IN", "Hindi": "hi-IN", "Marathi": "mr-IN",
             "Tamil": "ta-IN", "Bengali": "bn-IN"}

st.title("Read and Recall")
language = st.selectbox("Language of the book", list(LANGUAGES))
photo = st.file_uploader("Photo of one page", type=["jpg", "jpeg", "png"])

if photo:
    st.image(photo)
    if st.button("Read this page"):
        try:
            with st.spinner("Reading the page..."):
                st.session_state.text = read_page(photo.getvalue(), LANGUAGES[language])
        except Exception as e:
            st.error(f"Could not read the page. {e}")

if "text" in st.session_state:
    st.text_area("Text from the page", st.session_state.text, height=350)

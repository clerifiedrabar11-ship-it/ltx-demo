import streamlit as st

st.title("LTX 2.5 Demo")
st.write("Welcome! The real model connection comes next.")

prompt = st.text_input("Describe your video scene:")

if st.button("Generate"):
    if prompt:
        st.success("Prompt received: " + prompt)
        st.info("Real LTX-2.5 model will connect here soon.")
    else:
        st.warning("Please type a prompt first.")

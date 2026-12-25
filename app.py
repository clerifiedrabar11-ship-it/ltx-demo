
import streamlit as st

st.title("LTX 2.5 Demo")
st.write("Generate a video scene with a reference image and extended prompt.")

# --- Reference Image Upload ---
uploaded_image = st.file_uploader(
    "Upload a reference image (optional)",
    type=["png", "jpg", "jpeg", "webp"]
)

if uploaded_image is not None:
    st.image(uploaded_image, caption="Your reference image", use_container_width=True)

# --- Scene Prompt ---
st.subheader("Scene Prompt")
prompt = st.text_area(
    "Describe your video scene:",
    height=150,
    placeholder="Example: A vast empty sky at dusk, one tiny figure standing still..."
)

# --- Extended Scene Settings ---
st.subheader("Extended Scene Settings")
col1, col2 = st.columns(2)

with col1:
    duration = st.slider("Duration (seconds)", 2, 30, 5)

with col2:
    style = st.selectbox(
        "Visual style",
        ["Default", "Flat vector", "Cinematic", "Anime", "Realistic", "Watercolor"]
    )

# --- Generate Button ---
if st.button("Generate"):
    if prompt:
        st.success("Prompt received!")
        st.info("Scene: " + prompt[:100] + ("..." if len(prompt) > 100 else ""))
        st.write("**Duration:** " + str(duration) + " seconds")
        st.write("**Style:** " + style)

        if uploaded_image is not None:
            st.write("**Reference image:** Uploaded")
        else:
            st.write("**Reference image:** None")

        st.warning("Real LTX-2.5 model connection comes next. This is a working demo.")
    else:
        st.warning("Please type a prompt first.")

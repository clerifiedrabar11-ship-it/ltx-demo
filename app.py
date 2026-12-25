import streamlit as st
import requests
import time

st.title("LTX 2.5 Demo")
st.write("Generate real videos with LTX-2.5 AI")

# --- Settings ---
api_key = "ltxv_o6qWtaOcv7ntEQwswMWocE0wqKvshFaTd6Z9_q7kClk"

# --- Reference Image Upload ---
uploaded_image = st.file_uploader("Upload a reference image (optional)", type=["png", "jpg", "jpeg", "webp"])
if uploaded_image:
    st.image(uploaded_image, caption="Your reference image", use_column_width=True)

# --- Prompt ---
prompt = st.text_area("Describe your video scene:", max_chars=500, height=120)
if st.button("Use sample prompt"):
    prompt = "A cinematic aerial shot flying over a futuristic city at sunset, neon lights reflecting on glass buildings, volumetric fog between skyscrapers"
    st.rerun()

# --- Duration ---
duration = st.slider("Duration (seconds)", min_value=2, max_value=20, value=8)

# --- Style ---
style = st.selectbox("Visual style", ["Cinematic", "Anime", "Flat vector", "Photorealistic", "Watercolor", "3D Render"])

# --- Generate ---
if st.button("Generate Video"):
    if not prompt:
        st.warning("Please type a prompt first.")
    else:
        with st.spinner("Generating your video... this may take a minute."):
            try:
                # Prepare request
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }

                payload = {
                    "prompt": prompt,
                    "style": style,
                    "duration": duration,
                    "model": "ltx-2-5-fast"
                }

                # Call LTX API
                response = requests.post(
                    "https://api.ltx.video/v1/generate",
                    headers=headers,
                    json=payload,
                    timeout=120
                )

                if response.status_code == 200:
                    result = response.json()
                    video_url = result.get("video_url", "")
                    if video_url:
                        st.success("Video generated!")
                        st.video(video_url)
                    else:
                        st.error("No video URL returned. Check your API key.")
                        st.write(result)
                else:
                    st.error(f"API error: {response.status_code}")
                    st.write(response.text)

            except Exception as e:
                st.error(f"Something went wrong: {e}")

# --- Summary ---
st.divider()
st.subheader("Your Settings")
st.write(f"**Scene:** {prompt if prompt else 'Not set'}")
st.write(f"**Duration:** {duration} seconds")
st.write(f"**Style:** {style}")
st.write(f"**Image:** {'Uploaded - ' + uploaded_image.name if uploaded_image else 'None'}")

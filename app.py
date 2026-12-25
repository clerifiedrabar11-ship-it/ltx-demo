import streamlit as st
from huggingface_hub import InferenceClient

st.title("LTX 2.5 Demo")
st.write("Generate real videos with LTX-Video AI (Free via Hugging Face)")

# --- Hugging Face Settings ---
hf_token = "[HF_TOKEN_1]"

client = InferenceClient(
    provider="auto",
    api_key=hf_token
)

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
duration = st.slider("Duration (seconds)", min_value=2, max_value=10, value=5)

# --- Style ---
style = st.selectbox("Visual style", ["Cinematic", "Anime", "Flat vector", "Photorealistic", "Watercolor", "3D Render"])

# --- Model ---
model = st.selectbox("Model", [
    "Wan-AI/Wan2.2-TI2V-5B",
    "Lightricks/LTX-Video-0.9.8-13B-distilled"
])

# --- Generate ---
if st.button("Generate Video"):
    if not prompt:
        st.warning("Please type a prompt first.")
    else:
        status_box = st.empty()
        try:
            status_box.info("Generating your video... this may take a minute.")

            full_prompt = f"{style} style. {prompt}"

            # Use the new InferenceClient SDK
            video_bytes = client.text_to_video(
                full_prompt,
                model=model,
                num_frames=duration * 8,
                guidance_scale=7.5
            )

            if video_bytes:
                status_box.success("Video generated!")
                st.video(video_bytes)
                st.download_button(
                    label="Download Video",
                    data=video_bytes,
                    file_name="ltx_video.mp4",
                    mime="video/mp4"
                )
            else:
                status_box.error("No video was returned. Try again.")

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg:
                status_box.error("Invalid token. Check your Hugging Face API token.")
            elif "503" in error_msg:
                status_box.warning("Model is loading. Wait 1-2 minutes and try again.")
            elif "credit" in error_msg.lower() or "quota" in error_msg.lower():
                status_box.error("You may have run out of free credits. Try again tomorrow or upgrade.")
            else:
                status_box.error(f"Error: {error_msg}")

# --- Summary ---
st.divider()
st.subheader("Your Settings")
st.write(f"**Scene:** {prompt if prompt else 'Not set'}")
st.write(f"**Duration:** {duration} seconds")
st.write(f"**Style:** {style}")
st.write(f"**Model:** {model}")
st.write(f"**Image:** {'Uploaded - ' + uploaded_image.name if uploaded_image else 'None'}")

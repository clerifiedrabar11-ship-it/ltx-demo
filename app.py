import streamlit as st
import requests
import time
import base64

st.title("LTX 2.5 Demo")
st.write("Generate real videos with LTX-Video AI (Free via Hugging Face)")

# --- Hugging Face Settings ---
hf_token = "[HF_TOKEN_1]"
hf_headers = {
    "Authorization": f"Bearer {hf_token}",
    "Content-Type": "application/json"
}

# --- Reference Image Upload ---
uploaded_image = st.file_uploader("Upload a reference image (optional)", type=["png", "jpg", "jpeg", "webp"])
image_base64 = None
if uploaded_image:
    st.image(uploaded_image, caption="Your reference image", use_column_width=True)
    img_bytes = uploaded_image.read()
    image_base64 = base64.b64encode(img_bytes).decode("utf-8")

# --- Prompt ---
prompt = st.text_area("Describe your video scene:", max_chars=500, height=120)
if st.button("Use sample prompt"):
    prompt = "A cinematic aerial shot flying over a futuristic city at sunset, neon lights reflecting on glass buildings, volumetric fog between skyscrapers"
    st.rerun()

# --- Duration ---
duration = st.slider("Duration (seconds)", min_value=2, max_value=10, value=5)

# --- Style ---
style = st.selectbox("Visual style", ["Cinematic", "Anime", "Flat vector", "Photorealistic", "Watercolor", "3D Render"])

# --- Generate ---
if st.button("Generate Video"):
    if not prompt:
        st.warning("Please type a prompt first.")
    else:
        status_box = st.empty()
        try:
            # Step 1: Submit job to Hugging Face Inference API
            status_box.info("Submitting job to Hugging Face...")

            full_prompt = f"{style} style. {prompt}"

            payload = {
                "inputs": full_prompt,
                "parameters": {
                    "num_frames": duration * 8,
                    "num_inference_steps": 30,
                    "guidance_scale": 7.5
                },
                "options": {
                    "wait_for_model": True
                }
            }

            # If image uploaded, use image-to-video endpoint
            if image_base64:
                payload["inputs"] = {
                    "image": image_base64,
                    "prompt": full_prompt
                }

            response = requests.post(
                "https://api-inference.huggingface.co/models/Lightricks/LTX-Video-0.9.8-13B-distilled",
                headers=hf_headers,
                json=payload,
                timeout=300
            )

            if response.status_code == 200:
                content_type = response.headers.get("content-type", "")

                if "video" in content_type or "mp4" in content_type:
                    status_box.success("Video generated!")
                    st.video(response.content)
                    st.download_button(
                        label="Download Video",
                        data=response.content,
                        file_name="ltx_video.mp4",
                        mime="video/mp4"
                    )
                elif "image" in content_type or "jpeg" in content_type:
                    status_box.success("Frame generated!")
                    st.image(response.content)
                else:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        st.video(bytes(result[0]))
                    else:
                        st.error("Unexpected response format.")
                        st.write(result)

            elif response.status_code == 503:
                result = response.json()
                eta = result.get("estimated_time", 60)
                status_box.warning(f"Model is loading. Please wait {eta} seconds and try again.")

            elif response.status_code == 401:
                st.error("Invalid token. Check your Hugging Face API token.")

            else:
                st.error(f"API error: {response.status_code}")
                st.write(response.text)

        except requests.exceptions.Timeout:
            st.error("Request timed out. The model may be loading. Try again in a minute.")
        except Exception as e:
            st.error(f"Something went wrong: {e}")

# --- Summary ---
st.divider()
st.subheader("Your Settings")
st.write(f"**Scene:** {prompt if prompt else 'Not set'}")
st.write(f"**Duration:** {duration} seconds")
st.write(f"**Style:** {style}")
st.write(f"**Image:** {'Uploaded - ' + uploaded_image.name if uploaded_image else 'None'}")

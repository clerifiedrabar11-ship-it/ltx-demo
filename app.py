import streamlit as st
import requests
import time

st.title("LTX 2.5 Demo")
st.write("Generate real videos with LTX-2.5 AI")

api_key = "ltxv_o6qWtaOcv7ntEQwswMWocE0wqKvshFaTd6Z9_q7kClk"
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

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

# --- Model ---
model = st.selectbox("Model", ["ltx-2-5-fast", "ltx-2-5-pro"])

# --- Generate ---
if st.button("Generate Video"):
    if not prompt:
        st.warning("Please type a prompt first.")
    else:
        status_box = st.empty()
        try:
            # Step 1: Submit the job
            status_box.info("Submitting job to LTX-2.5...")

            payload = {
                "prompt": prompt,
                "model": model,
                "duration": duration,
                "resolution": "1280x720",
                "fps": 24
            }

            response = requests.post(
                "https://api.ltx.io/v2/text-to-video",
                headers=headers,
                json=payload,
                timeout=30
            )

            if response.status_code not in [200, 201, 202]:
                st.error(f"API error: {response.status_code}")
                st.write(response.text)
            else:
                job_data = response.json()
                job_id = job_data.get("id", "")

                if not job_id:
                    st.error("No job ID returned.")
                    st.write(job_data)
                else:
                    status_box.info(f"Job submitted! ID: {job_id}. Waiting for video...")

                    # Step 2: Poll for completion
                    for i in range(60):
                        time.sleep(5)
                        poll = requests.get(
                            f"https://api.ltx.io/v2/text-to-video/{job_id}",
                            headers=headers,
                            timeout=15
                        )

                        if poll.status_code == 200:
                            result = poll.json()
                            status_val = result.get("status", "")

                            if status_val == "completed":
                                video_url = result.get("result", {}).get("video_url", "")
                                if video_url:
                                    status_box.success("Video generated!")
                                    st.video(video_url)
                                    st.markdown(f"[Download Video]({video_url})")
                                else:
                                    st.error("No video URL in result.")
                                    st.write(result)
                                break
                            elif status_val == "failed":
                                error_msg = result.get("error", "Unknown error")
                                st.error(f"Generation failed: {error_msg}")
                                st.write(result)
                                break
                            else:
                                status_box.info(f"Status: {status_val}... ({(i+1)*5}s elapsed)")
                        else:
                            status_box.info(f"Polling... ({(i+1)*5}s elapsed)")
                    else:
                        st.warning("Timed out waiting. Check the LTX console for your video.")

        except Exception as e:
            st.error(f"Something went wrong: {e}")

# --- Summary ---
st.divider()
st.subheader("Your Settings")
st.write(f"**Scene:** {prompt if prompt else 'Not set'}")
st.write(f"**Duration:** {duration} seconds")
st.write(f"**Style:** {style}")
st.write(f"**Model:** {model}")
st.write(f"**Image:** {'Uploaded - ' + uploaded_image.name if uploaded_image else 'None'}")

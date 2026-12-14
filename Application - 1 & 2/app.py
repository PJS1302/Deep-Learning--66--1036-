# Main file for the Digital Image Processing Simulator

import streamlit as st
import numpy as np
from PIL import Image

# Import the functions from the modules folder
from modules.image_viewer import show_image_viewer
from modules.bits_bytes import show_bits_bytes
from modules.sampling import show_sampling
from modules.quantization import show_quantization

st.title("Digital Image Processing Simulator")
st.write("Upload an image and choose a module from the menu.")

uploaded_image = st.file_uploader("Choose a JPG or PNG image", type=["jpg", "jpeg", "png"])

if uploaded_image is not None:
    # Read the uploaded image and convert it into a NumPy array
    image = Image.open(uploaded_image).convert("RGB")
    rgb_image = np.array(image)

    # Convert RGB image to grayscale with the standard luminance weights
    gray_image = np.dot(rgb_image[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)

    # Let the user choose one module at a time from the sidebar
    selected_module = st.sidebar.radio(
        "Choose a module",
        ["Image Viewer", "Bits and Bytes", "Image Sampling", "Image Quantization"]
    )

    if selected_module == "Image Viewer":
        show_image_viewer(rgb_image, gray_image)

    elif selected_module == "Bits and Bytes":
        show_bits_bytes(rgb_image, gray_image)

    elif selected_module == "Image Sampling":
        show_sampling(rgb_image)

    elif selected_module == "Image Quantization":
        show_quantization(gray_image)

else:
    st.info("Upload an image to start the simulator.")

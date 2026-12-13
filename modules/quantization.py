# Module 4: Reduce the number of grayscale intensity levels

import streamlit as st
import numpy as np


def show_quantization(gray_image):
    st.header("Image Quantization")

    height = gray_image.shape[0]
    width = gray_image.shape[1]

    levels = st.selectbox("Choose intensity levels", [2, 4, 8, 16])

    # Calculate the gap between the intensity levels.
    # For example, 2 levels gives black and white.
    gap = 255 / (levels - 1)

    # Make a blank image to store the new pixel values
    quantized_image = np.zeros(gray_image.shape, dtype=np.uint8)

    # Change each grayscale pixel to the nearest selected level
    for row in range(height):
        for column in range(width):
            old_value = int(gray_image[row, column])
            new_value = round(old_value / gap) * gap
            quantized_image[row, column] = int(new_value)

    st.write("Original grayscale image")
    st.image(gray_image, clamp=True, use_container_width=True)

    st.write("Quantized image with", levels, "intensity levels")
    st.image(quantized_image, clamp=True, use_container_width=True)

    st.write("Original grayscale levels: 256")
    st.write("New grayscale levels:", levels)
    st.write("Quantization reduces the number of brightness values in the image.")

# Module 1: Display the original image, grayscale image, and pixel values

import streamlit as st


def show_image_viewer(rgb_image, gray_image):
    st.header("Image Viewer")

    height = rgb_image.shape[0]
    width = rgb_image.shape[1]

    st.subheader("Original RGB image")
    st.image(rgb_image, use_container_width=True)

    st.subheader("Grayscale image")
    st.image(gray_image, clamp=True, use_container_width=True)

    st.write("Image width:", width, "pixels")
    st.write("Image height:", height, "pixels")

    st.subheader("Check a pixel value")
    x = st.number_input("Enter X coordinate", min_value=0, max_value=width - 1, value=0)
    y = st.number_input("Enter Y coordinate", min_value=0, max_value=height - 1, value=0)

    pixel = rgb_image[int(y), int(x)]
    gray_value = gray_image[int(y), int(x)]

    st.write("RGB pixel value:", pixel)
    st.write("Grayscale value:", int(gray_value))

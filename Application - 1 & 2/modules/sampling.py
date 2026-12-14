# Module 3: Reduce image resolution by sampling rows and columns

import streamlit as st


def show_sampling(rgb_image):
    st.header("Image Sampling")

    height = rgb_image.shape[0]
    width = rgb_image.shape[1]

    factor = st.selectbox("Choose sampling factor", [2, 4, 8])

    # Keep every nth row and every nth column
    sampled_image = rgb_image[::factor, ::factor]
    new_height = sampled_image.shape[0]
    new_width = sampled_image.shape[1]

    st.write("Original image dimensions:", width, "x", height)
    st.image(rgb_image, caption="Original image", use_container_width=True)

    st.write("Sampled image dimensions:", new_width, "x", new_height)
    st.image(sampled_image, caption="Sampled image", use_container_width=True)

    original_pixels = width * height
    sampled_pixels = new_width * new_height

    st.write("Original pixel count:", original_pixels)
    st.write("Sampled pixel count:", sampled_pixels)

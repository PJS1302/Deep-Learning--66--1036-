# Module 2: Show image dimensions, pixel count, and memory size

import streamlit as st


def show_bits_bytes(rgb_image, gray_image):
    st.header("Bits and Bytes Analyzer")

    height = rgb_image.shape[0]
    width = rgb_image.shape[1]
    total_pixels = width * height

    # Each RGB pixel has 3 values. Each value uses 1 byte.
    rgb_bytes = total_pixels * 3

    # Each grayscale pixel has 1 value, which uses 1 byte.
    gray_bytes = total_pixels

    st.write("Image width:", width, "pixels")
    st.write("Image height:", height, "pixels")
    st.write("Total number of pixels:", total_pixels)
    st.write("RGB bits per pixel: 24 bits")
    st.write("Grayscale bits per pixel: 8 bits")

    st.write("RGB image memory:", rgb_bytes, "bytes")
    st.write("RGB image memory:", round(rgb_bytes / 1024, 2), "KB")
    st.write("Grayscale image memory:", gray_bytes, "bytes")
    st.write("Grayscale image memory:", round(gray_bytes / 1024, 2), "KB")

    st.caption("Memory values are for uncompressed pixels, not the JPG or PNG file size.")

    st.subheader("Look up a pixel")
    x = st.number_input("X coordinate", min_value=0, max_value=width - 1, value=0)
    y = st.number_input("Y coordinate", min_value=0, max_value=height - 1, value=0)

    st.write("RGB pixel value:", rgb_image[int(y), int(x)])
    st.write("Grayscale value:", int(gray_image[int(y), int(x)]))


"""
BioLens - MRI Viewer

Features:
1. Upload NIfTI MRI files.
2. Upload DICOM MRI series.
3. Navigate through MRI slices.
4. Display safe technical metadata.
5. Analyse a selected slice using local Qwen2.5-VL
   through the BioLens LangGraph workflow.

For educational and research use only.
"""

import streamlit as st

from biolens.imaging import (
    load_volume,
    render
)

from biolens.graph import run_biolens


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="BioLens | MRI Research Assistant",
    page_icon="🧠",
    layout="wide"
)


# ==================================================
# 2. CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>
    .main {
        background-color: #f7f9fc;
    }

    .block-container {
        padding-top: 2rem;
    }

    .main-title {
        font-size: 34px;
        font-weight: 700;
        color: #183153;
    }

    .subtitle {
        font-size: 15px;
        color: #65758b;
    }

    .info-card {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e5eaf0;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# 3. HEADER
# ==================================================

st.markdown(
    '<div class="main-title">🧠 BioLens</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Local Biomedical Research Assistant | MRI Viewer'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ==================================================
# 4. SIDEBAR
# ==================================================

with st.sidebar:

    st.title("BioLens")

    st.caption("Biomedical AI Research Platform")

    st.divider()

    st.subheader("MRI Viewer")

    st.write(
        "Upload an MRI volume and explore "
        "its individual slices."
    )

    st.divider()

    st.info(
        "MRI images are processed locally "
        "through your configured BioLens pipeline."
    )


# ==================================================
# 5. MRI FILE UPLOAD
# ==================================================

st.subheader("Upload MRI Scan")

st.write(
    "Upload a NIfTI file or all the DICOM files "
    "belonging to one MRI series."
)

uploaded_files = st.file_uploader(
    "Choose MRI files",
    accept_multiple_files=True,
    help=(
        "Supported formats: .nii, .nii.gz and .dcm. "
        "For DICOM, select the complete series."
    )
)


# ==================================================
# 6. LOAD MRI VOLUME
# ==================================================

if uploaded_files:

    try:

        file_data = [
            (file.name, file.getvalue())
            for file in uploaded_files
        ]

        with st.spinner("Loading MRI volume..."):

            volume, metadata = load_volume(file_data)

        if volume.ndim != 3:

            st.error(
                "The uploaded file did not produce "
                "a supported 3D MRI volume."
            )

            st.stop()

        if volume.shape[0] == 0:

            st.error("The MRI volume contains no slices.")

            st.stop()

        st.success("MRI volume loaded successfully.")

        # Store the loaded volume for this session.
        st.session_state["mri_volume"] = volume
        st.session_state["mri_metadata"] = metadata

    except Exception as error:

        st.error(
            f"Unable to load MRI files: {error}"
        )

        st.stop()


# ==================================================
# 7. DISPLAY MRI VIEWER
# ==================================================

if "mri_volume" in st.session_state:

    volume = st.session_state["mri_volume"]

    metadata = st.session_state["mri_metadata"]

    total_slices = volume.shape[0]

    st.divider()

    st.subheader("MRI Scan Viewer")

    left, right = st.columns([2, 1])

    # --------------------------------------------------
    # Slice navigation
    # --------------------------------------------------

    with left:

        selected_slice = st.slider(
            "Navigate through MRI slices",
            min_value=0,
            max_value=total_slices - 1,
            value=total_slices // 2,
            step=1
        )

        st.caption(
            f"Slice {selected_slice + 1} "
            f"of {total_slices}"
        )

        selected_image = render(
            volume[selected_slice]
        )

        st.image(
            selected_image,
            caption=f"MRI Slice {selected_slice + 1}",
            use_container_width=True
        )

    # --------------------------------------------------
    # MRI metadata
    # --------------------------------------------------

    with right:

        st.subheader("Scan Information")

        st.metric(
            "Total slices",
            total_slices
        )

        st.metric(
            "Image height",
            volume.shape[1]
        )

        st.metric(
            "Image width",
            volume.shape[2]
        )

        st.write("Technical metadata")

        # Metadata is generated by imaging.py
        # and uses a safe allowlist for DICOM fields.
        st.json(metadata)

    # ==================================================
    # 8. AI IMAGE ANALYSIS
    # ==================================================

    st.divider()

    st.subheader("Ask BioLens about this MRI slice")

    image_question = st.text_area(
        "Enter your research question",
        value=(
            "Describe the visible image characteristics "
            "and mention any limitations in interpreting "
            "this MRI slice."
        ),
        height=100
    )

    analyse_button = st.button(
        "Analyse selected MRI slice",
        type="primary",
        use_container_width=True
    )

    if analyse_button:

        if not image_question.strip():

            st.warning(
                "Please enter a question before analysis."
            )

        else:

            with st.spinner(
                "BioLens is analysing the MRI image..."
            ):

                try:

                    result = run_biolens(
                        question=image_question,
                        mode="image",
                        thread_id="biolens-mri-session",
                        image=selected_image,
                        image_question=image_question
                    )

                    st.session_state["mri_answer"] = (
                        result.get(
                            "answer",
                            "No analysis was generated."
                        )
                    )

                except Exception as error:

                    st.error(
                        f"MRI analysis failed: {error}"
                    )

    # --------------------------------------------------
    # Display AI result
    # --------------------------------------------------

    if "mri_answer" in st.session_state:

        st.subheader("BioLens Analysis")

        st.markdown(
            st.session_state["mri_answer"]
        )

        st.warning(
            "Research and educational use only. "
            "This output is not a medical diagnosis "
            "and must not be used for clinical decisions."
        )


# ==================================================
# 9. EMPTY STATE
# ==================================================

else:

    st.info(
        "Upload an MRI volume to start exploring "
        "the scan and analysing individual slices."
    )

    st.markdown(
        """
        **Supported MRI formats**

        - NIfTI: `.nii`, `.nii.gz`
        - DICOM: `.dcm` files

        **What you can do**

        - Explore MRI slices.
        - View safe scan metadata.
        - Ask questions about a selected slice.
        - Receive locally generated AI observations.
        """
    )


# ==================================================
# 10. FOOTER
# ==================================================

st.divider()

st.caption(
    "BioLens | Local Biomedical Research Assistant | "
    "Educational and research use only"
)

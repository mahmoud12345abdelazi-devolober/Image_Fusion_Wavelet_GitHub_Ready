# Image Fusion Using Haar Wavelet Transform

A Python desktop application that fuses two grayscale images using a multi-level 2-D Haar Discrete Wavelet Transform (DWT). The application provides a Tkinter graphical interface for selecting images, choosing the decomposition depth and fusion rule, optionally denoising detail coefficients, viewing the fused result, and saving it as a PNG image.

## Features

- Load two images in PNG, JPG/JPEG, BMP, TIF, or TIFF format.
- Convert both input images to grayscale.
- Apply a multi-level 2-D Haar wavelet decomposition.
- Fuse approximation and detail coefficients using one of two rules:
  - **Maximum:** select the coefficient with the greater absolute magnitude.
  - **Average:** calculate the arithmetic mean of the corresponding coefficients.
- Optionally apply soft-thresholding to detail coefficients.
- Reconstruct and preview the fused image.
- Save the fused output as a PNG file.
- Display PSNR and a global SSIM-style estimate against each input image.

## Project files

```text
Image_Fusion_Wavelet/
├── main.py          # Wavelet transform, fusion algorithm, metrics, and Tkinter GUI
├── requirements.txt # Third-party Python dependencies
├── README.md        # Project documentation
├── .gitignore       # Files excluded from Git
├── tests/
│   └── test_wavelet.py
└── DIP_Report.pdf   # Project report
```

## Requirements

- Python 3.9 or newer
- NumPy
- Pillow
- Tkinter (usually included with Python; on some Linux distributions it must be installed separately)

## Installation

1. Clone this repository:

   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   cd Image_Fusion_Wavelet
   ```

2. (Recommended) Create and activate a virtual environment:

   **Windows**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the Python packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

   If Tkinter is missing on Ubuntu/Debian, install the operating-system package:

   ```bash
   sudo apt install python3-tk
   ```

## Run the application

From the project directory, execute:

```bash
python main.py
```

The application window will open.

1. Click **Choose Image A** and select the first image.
2. Click **Choose Image B** and select the second image.
3. Select the number of wavelet decomposition levels (1–4).
4. Choose **Maximum** or **Average** as the fusion rule.
5. Optionally enable **Denoise**.
6. Click **Fuse Images** to create and preview the fused image.
7. Click **Save Result** to save the result as a PNG file.

### Image size handling

The implementation crops both images to their common top-left overlapping dimensions. It then crops the dimensions down to multiples of `2 ** levels`, as required by the current Haar implementation. Therefore, some border pixels may be discarded. Very small images may not support the selected number of levels.

## How it works

### 1. One-dimensional Haar transform

`forward1()` combines adjacent samples into low-frequency (approximation) and high-frequency (detail) coefficients, using normalization by `sqrt(2)`. `inverse1()` performs the corresponding inverse operation.

### 2. Two-dimensional decomposition

`dwt2()` applies the 1-D transform first across rows and then down columns. Each level produces three detail sub-bands (`LH`, `HL`, and `HH`) and a smaller approximation (`LL`). The next decomposition level is applied to the approximation band.

### 3. Coefficient fusion

The two source images are decomposed independently. Their approximation coefficients and corresponding detail coefficients are combined using the selected fusion rule:

- **Maximum:** choose the coefficient whose absolute value is larger.
- **Average:** average the two corresponding coefficients.

### 4. Optional detail denoising

When enabled, the program estimates a threshold for each detail band and applies soft-thresholding. This can suppress small coefficients, but may also remove fine image details.

### 5. Reconstruction

`idwt2()` applies the inverse transform from the deepest level back to the original resolution. The reconstructed values are rounded, clipped to the 8-bit grayscale range, and returned as a Pillow image.

## Main functions

| Function | Responsibility |
|---|---|
| `forward1(x)` | 1-D forward Haar transform. |
| `inverse1(a, d)` | 1-D inverse Haar transform. |
| `dwt2(img, levels)` | Multi-level 2-D Haar decomposition. |
| `idwt2(approx, bands)` | Reconstructs an image from wavelet coefficients. |
| `fuse(a_img, b_img, levels, rule, denoise)` | Performs image preparation, decomposition, coefficient fusion, optional denoising, and reconstruction. |
| `psnr(a, b)` | Calculates Peak Signal-to-Noise Ratio in decibels. |
| `ssim_estimate(a, b)` | Calculates a global SSIM-style estimate. |
| `App` | Implements the Tkinter graphical user interface. |

## Testing

Run the included transform reconstruction tests with:

```bash
python -m unittest discover -s tests -v
```

The tests verify that the forward and inverse Haar transforms reconstruct supported even-sized arrays with negligible floating-point error.

## Important notes and limitations

- Inputs are converted to grayscale; color information is not preserved.
- Images are aligned by top-left cropping only. The application does not perform image registration, feature matching, or geometric alignment. For meaningful fusion, the input images should already be aligned and depict the same scene.
- The reported PSNR values compare the fused output separately with each source image. They are similarity measurements, not proof of fusion quality; there is no ground-truth fused reference image.
- `ssim_estimate()` uses global image statistics (mean, variance, and covariance). It is an estimate and is **not** the standard local-window SSIM implementation.
- The optional denoising threshold can reduce noise but may also suppress useful high-frequency details.
- The current ZIP archive does not include the two sample JPEG images mentioned in the PDF report. Add them to the repository only if you have the right to redistribute them, and document their source/licence.

## Report

See [`DIP_Report.pdf`](DIP_Report.pdf) for the submitted project report, interface screenshots, described experiments, and team information.

## Team

The team members are listed in the project report (`DIP_Report.pdf`). Please verify the spelling and preferred public display of every member's name before publishing the repository.

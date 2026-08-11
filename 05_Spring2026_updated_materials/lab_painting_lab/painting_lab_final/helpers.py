"""
helpers.py  —  MLE/MAP Painters Lab  (v2.0)

Everything in this file is also inlined into the notebook for convenience.
Students should NOT modify this file.

Provides:
  sample_gaussian(mean, cov, n, rng)  — numerically stable multivariate sampler
  show_grid(images, ...)              — image grid display

The decode() function and the PCA pipeline are set up inside the notebook
itself (cells 0.1 and 0.2), because they depend on the fitted PCA object.
"""

from __future__ import annotations
import numpy as np
import matplotlib.pyplot as plt
from typing import Optional


def sample_gaussian(
    mean: np.ndarray,
    cov: np.ndarray,
    n: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """
    Sample n points from N(mean, cov).

    Uses an eigendecomposition so that rank-deficient covariance matrices
    (e.g. MLE on n < d samples) work without raising LinAlgError.
    Negative eigenvalues from floating-point noise are clipped to zero.
    """
    mean = np.asarray(mean, dtype=np.float64).ravel()
    cov  = np.asarray(cov,  dtype=np.float64)
    w, V = np.linalg.eigh((cov + cov.T) / 2)
    w    = np.clip(w, 0.0, None)
    L    = V * np.sqrt(w)[None, :]
    eps  = rng.standard_normal((n, mean.shape[0]))
    return mean[None, :] + eps @ L.T


def show_grid(
    images: np.ndarray,
    titles: Optional[list] = None,
    rows: int = 1,
    figsize: Optional[tuple] = None,
    suptitle: Optional[str] = None,
) -> None:
    """Display a grid of uint8 images."""
    images = np.asarray(images)
    if images.ndim == 3:
        images = images[None, ...]
    K    = images.shape[0]
    cols = int(np.ceil(K / rows))
    if figsize is None:
        figsize = (2.3 * cols, 2.5 * rows)
    fig, axes = plt.subplots(rows, cols, figsize=figsize, squeeze=False)
    for k in range(rows * cols):
        ax = axes[k // cols][k % cols]
        ax.set_xticks([]); ax.set_yticks([])
        if k < K:
            ax.imshow(images[k])
            if titles is not None and k < len(titles):
                ax.set_title(titles[k], fontsize=9)
        else:
            ax.axis('off')
    if suptitle:
        fig.suptitle(suptitle, fontsize=11, fontweight='bold')
    plt.tight_layout()
    plt.show()

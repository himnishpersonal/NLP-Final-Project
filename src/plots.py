"""Plots for reports; labels are consistent across analysis commands."""

from .data import LABELS


def confusion_matrix_plot(matrix, path, title):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 5))
    image = ax.imshow(matrix, cmap="Blues", vmin=0)
    ax.set(
        xticks=range(3),
        yticks=range(3),
        xticklabels=LABELS,
        yticklabels=LABELS,
        xlabel="Predicted label",
        ylabel="Gold label",
        title=title,
    )
    threshold = max(max(row) for row in matrix) / 2
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            ax.text(
                j,
                i,
                str(value),
                ha="center",
                va="center",
                color="white" if value > threshold else "black",
            )
    fig.colorbar(image, ax=ax, label="Examples")
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

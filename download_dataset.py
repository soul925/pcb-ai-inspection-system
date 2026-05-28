import kagglehub
import shutil

# Download dataset
path = kagglehub.dataset_download(
    "norbertelter/pcb-defect-dataset"
)

print("Downloaded to:", path)

# Copy to D drive
destination = "/mnt/d/real_dataset"

shutil.copytree(path, destination, dirs_exist_ok=True)

print("Copied to:", destination)

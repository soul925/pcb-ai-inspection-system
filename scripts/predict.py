from ultralytics import YOLO

# Load trained model
model = YOLO("../runs/detect/train-7/weights/best.pt")

# Run prediction
results = model.predict(
    source="../DeepPCB/PCBData/group00041/00041/00041000_test.jpg",
    save=True,
    conf=0.25
)

print("Prediction complete")
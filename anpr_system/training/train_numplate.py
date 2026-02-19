from ultralytics import YOLO
import torch

def main():
    
    # check device
    
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")

    #loading pretrained model......
    model = YOLO("yolov8n.pt")

    #model training....
    model.train(
        data="archive/dataset.yaml",
        epochs=10,
        imgsz=640,
        batch=4,
        patience=20,
        device=device,
        workers=4,
        project="runs/number_plate",
        name="yolov8n_numplate",
        exist_ok=True
    )

    #Validating the trained model
    model.val(
        data="archive/dataset.yaml",
        device=device
    )

    print("Training complete!")
    print("Best model saved at:")
    print("runs/number_plate/yolov8n_numplate/weights/best.pt")

if __name__ == "__main__":
    main()

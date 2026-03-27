"""
Plant Disease Detection - PyTorch Training Script
Uses MobileNetV2 transfer learning for 5-class classification:
  Bacteria, Fungi, Healthy, Pests, Virus
Dataset: ~40K images (8K per class), 512x512 RGB
"""

import os
import sys
import json
import time
import copy
import random
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset, random_split
from torchvision import transforms, models
from PIL import Image

# ── Configuration ──────────────────────────────────────────────
DATASET_DIR = os.path.join(os.path.dirname(__file__), '..', 'dataset')
MODEL_DIR = os.path.dirname(__file__)
IMG_SIZE = 224
BATCH_SIZE = 32
NUM_WORKERS = 0        # Windows-safe
EPOCHS = 5             # MobileNetV2 converges fast with transfer learning
LR = 1e-3              # Head LR
FINE_TUNE_LR = 1e-5    # Fine-tune LR
FINE_TUNE_EPOCHS = 3
VAL_SPLIT = 0.15
SEED = 42
MAX_PER_CLASS = 800    # Limit per class for practical CPU training
CLASS_NAMES = ['Bacteria', 'Fungi', 'Healthy', 'Pests', 'Virus']

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ── Dataset ────────────────────────────────────────────────────
class PlantDiseaseDataset(Dataset):
    """Loads images from folder-per-class layout."""

    def __init__(self, root_dir, transform=None):
        self.transform = transform
        self.samples = []   # (path, label_idx)
        self.class_to_idx = {c: i for i, c in enumerate(CLASS_NAMES)}

        for cls_name in CLASS_NAMES:
            cls_dir = os.path.join(root_dir, cls_name)
            if not os.path.isdir(cls_dir):
                print(f"WARNING: class folder not found: {cls_dir}")
                continue
            label = self.class_to_idx[cls_name]
            files = [f for f in os.listdir(cls_dir)
                     if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.webp'))]
            if MAX_PER_CLASS and len(files) > MAX_PER_CLASS:
                random.seed(SEED)
                files = random.sample(files, MAX_PER_CLASS)
            for fname in files:
                self.samples.append((os.path.join(cls_dir, fname), label))

        random.seed(SEED)
        random.shuffle(self.samples)
        print(f"  Loaded {len(self.samples)} images across {len(CLASS_NAMES)} classes")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]
        img = Image.open(path).convert('RGB')
        if self.transform:
            img = self.transform(img)
        return img, label


# ── Transforms ─────────────────────────────────────────────────
train_transform = transforms.Compose([
    transforms.RandomResizedCrop(IMG_SIZE, scale=(0.8, 1.0)),
    transforms.RandomHorizontalFlip(),
    transforms.RandomVerticalFlip(),
    transforms.RandomRotation(20),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])

val_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(IMG_SIZE),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225]),
])


# ── Model ──────────────────────────────────────────────────────
def create_model(num_classes=5, pretrained=True):
    """MobileNetV2 with frozen backbone + custom classifier head."""
    weights = models.MobileNet_V2_Weights.DEFAULT if pretrained else None
    model = models.mobilenet_v2(weights=weights)

    # Freeze backbone
    for param in model.features.parameters():
        param.requires_grad = False

    # Replace classifier
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(in_features, 256),
        nn.ReLU(inplace=True),
        nn.Dropout(0.2),
        nn.Linear(256, num_classes),
    )
    return model


def unfreeze_backbone(model, num_layers=5):
    """Unfreeze the last `num_layers` feature blocks for fine-tuning."""
    # MobileNetV2 has 19 inverted-residual blocks in model.features
    total = len(model.features)
    for i, block in enumerate(model.features):
        if i >= total - num_layers:
            for param in block.parameters():
                param.requires_grad = True


# ── Training loop ──────────────────────────────────────────────
def train_one_epoch(model, loader, criterion, optimizer):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        outputs = model(images)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()

        running_loss += loss.item() * images.size(0)
        _, preds = outputs.max(1)
        correct += preds.eq(labels).sum().item()
        total += labels.size(0)
    return running_loss / total, correct / total


@torch.no_grad()
def evaluate(model, loader, criterion):
    model.eval()
    running_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        outputs = model(images)
        loss = criterion(outputs, labels)
        running_loss += loss.item() * images.size(0)
        _, preds = outputs.max(1)
        correct += preds.eq(labels).sum().item()
        total += labels.size(0)
    return running_loss / total, correct / total


# ── Main ───────────────────────────────────────────────────────
def main():
    torch.manual_seed(SEED)
    np.random.seed(SEED)

    print("=" * 60)
    print("  PLANT DISEASE DETECTION — MODEL TRAINING (PyTorch)")
    print("=" * 60)
    print(f"  Device     : {device}")
    print(f"  Dataset    : {os.path.abspath(DATASET_DIR)}")
    print(f"  Image size : {IMG_SIZE}x{IMG_SIZE}")
    print(f"  Batch size : {BATCH_SIZE}")
    print(f"  Classes    : {CLASS_NAMES}")
    print()

    # ── Load dataset ───────────────────────────────────────────
    print("[1/5] Loading dataset …")
    full_dataset = PlantDiseaseDataset(DATASET_DIR, transform=None)
    n_val = int(len(full_dataset) * VAL_SPLIT)
    n_train = len(full_dataset) - n_val
    train_ds, val_ds = random_split(
        full_dataset, [n_train, n_val],
        generator=torch.Generator().manual_seed(SEED),
    )

    # Apply transforms via wrapper
    class TransformSubset(Dataset):
        def __init__(self, subset, transform):
            self.subset = subset
            self.transform = transform
        def __len__(self):
            return len(self.subset)
        def __getitem__(self, idx):
            img, label = self.subset[idx]
            if isinstance(img, Image.Image) is False:
                path, label = self.subset.dataset.samples[self.subset.indices[idx]]
                img = Image.open(path).convert('RGB')
            if self.transform:
                img = self.transform(img)
            return img, label

    train_loader = DataLoader(
        TransformSubset(train_ds, train_transform),
        batch_size=BATCH_SIZE, shuffle=True, num_workers=NUM_WORKERS,
    )
    val_loader = DataLoader(
        TransformSubset(val_ds, val_transform),
        batch_size=BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS,
    )
    print(f"  Train: {n_train}  |  Val: {n_val}")

    # ── Create model ───────────────────────────────────────────
    print("\n[2/5] Creating MobileNetV2 (pretrained, head only) …")
    model = create_model(num_classes=len(CLASS_NAMES)).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=LR,
    )
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=4, gamma=0.3)

    # ── Phase 1: Train head ────────────────────────────────────
    print(f"\n[3/5] Phase 1 — Training classifier head ({EPOCHS} epochs) …")
    best_acc = 0.0
    best_weights = None
    for epoch in range(1, EPOCHS + 1):
        t0 = time.time()
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer)
        val_loss, val_acc = evaluate(model, val_loader, criterion)
        scheduler.step()
        elapsed = time.time() - t0
        print(f"  Epoch {epoch:>2}/{EPOCHS}  "
              f"train_loss={train_loss:.4f}  train_acc={train_acc:.4f}  "
              f"val_loss={val_loss:.4f}  val_acc={val_acc:.4f}  "
              f"({elapsed:.0f}s)")
        if val_acc > best_acc:
            best_acc = val_acc
            best_weights = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_weights)
    print(f"  ✓ Best Phase-1 val_acc = {best_acc:.4f}")

    # ── Phase 2: Fine-tune backbone ────────────────────────────
    print(f"\n[4/5] Phase 2 — Fine-tuning last 5 backbone blocks ({FINE_TUNE_EPOCHS} epochs) …")
    unfreeze_backbone(model, num_layers=5)
    optimizer_ft = optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=FINE_TUNE_LR,
    )
    scheduler_ft = optim.lr_scheduler.CosineAnnealingLR(optimizer_ft, T_max=FINE_TUNE_EPOCHS)

    for epoch in range(1, FINE_TUNE_EPOCHS + 1):
        t0 = time.time()
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer_ft)
        val_loss, val_acc = evaluate(model, val_loader, criterion)
        scheduler_ft.step()
        elapsed = time.time() - t0
        print(f"  Epoch {epoch:>2}/{FINE_TUNE_EPOCHS}  "
              f"train_loss={train_loss:.4f}  train_acc={train_acc:.4f}  "
              f"val_loss={val_loss:.4f}  val_acc={val_acc:.4f}  "
              f"({elapsed:.0f}s)")
        if val_acc > best_acc:
            best_acc = val_acc
            best_weights = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_weights)
    print(f"  ✓ Best overall val_acc = {best_acc:.4f}")

    # ── Save ───────────────────────────────────────────────────
    print("\n[5/5] Saving model & labels …")
    save_path = os.path.join(MODEL_DIR, 'plant_disease_model.pth')
    torch.save({
        'model_state_dict': model.state_dict(),
        'class_names': CLASS_NAMES,
        'img_size': IMG_SIZE,
        'val_accuracy': best_acc,
    }, save_path)
    print(f"  ✓ Model saved to {save_path}")

    labels_path = os.path.join(MODEL_DIR, 'class_labels.json')
    with open(labels_path, 'w') as f:
        json.dump({str(i): c for i, c in enumerate(CLASS_NAMES)}, f, indent=2)
    print(f"  ✓ Labels saved to {labels_path}")

    print("\n" + "=" * 60)
    print(f"  TRAINING COMPLETE — Final val accuracy: {best_acc*100:.2f}%")
    print("=" * 60)


if __name__ == '__main__':
    main()

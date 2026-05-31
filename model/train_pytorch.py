"""Plant Disease Detection - PyTorch training (accuracy-focused)."""

import argparse
import copy
import json
import os
import random
import time

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from PIL import Image
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler, random_split
from torchvision import models, transforms

# ── Configuration ──────────────────────────────────────────────
DATASET_DIR = os.path.join(os.path.dirname(__file__), '..', 'dataset')
MODEL_DIR = os.path.dirname(__file__)
IMG_SIZE = 224
BATCH_SIZE = 32
NUM_WORKERS = 0        # Windows-safe
EPOCHS = 10            # Phase-1 (head training)
LR = 8e-4             # Head LR
FINE_TUNE_LR = 8e-6    # Fine-tune LR
FINE_TUNE_EPOCHS = 6
VAL_SPLIT = 0.15
SEED = 42
MAX_PER_CLASS = 0      # 0 => use all samples
EARLY_STOPPING_PATIENCE = 5
CLASS_NAMES = ['Bacteria', 'Fungi', 'Healthy', 'Pests', 'Virus']

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ── Dataset ────────────────────────────────────────────────────
class PlantDiseaseDataset(Dataset):
    """Loads images from folder-per-class layout."""

    def __init__(self, root_dir, transform=None, max_per_class=0):
        self.transform = transform
        self.samples = []   # (path, label_idx)
        self.class_to_idx = {c: i for i, c in enumerate(CLASS_NAMES)}
        self.class_counts = {c: 0 for c in CLASS_NAMES}

        for cls_name in CLASS_NAMES:
            cls_dir = os.path.join(root_dir, cls_name)
            if not os.path.isdir(cls_dir):
                print(f"WARNING: class folder not found: {cls_dir}")
                continue
            label = self.class_to_idx[cls_name]
            files = [f for f in os.listdir(cls_dir)
                     if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.webp'))]
            if max_per_class and len(files) > max_per_class:
                random.seed(SEED)
                files = random.sample(files, max_per_class)
            for fname in files:
                self.samples.append((os.path.join(cls_dir, fname), label))
                self.class_counts[cls_name] += 1

        random.seed(SEED)
        random.shuffle(self.samples)
        print(f"  Loaded {len(self.samples)} images across {len(CLASS_NAMES)} classes")
        print(f"  Per-class counts: {self.class_counts}")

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


def build_weighted_sampler(dataset, split_indices):
    """Create weighted sampler to reduce class imbalance impact."""
    labels = []
    for idx in split_indices:
        _, label = dataset.samples[idx]
        labels.append(label)

    class_sample_count = np.bincount(labels, minlength=len(CLASS_NAMES)).astype(np.float32)
    class_sample_count[class_sample_count == 0] = 1.0
    class_weights = 1.0 / class_sample_count
    sample_weights = np.array([class_weights[l] for l in labels], dtype=np.float32)

    sampler = WeightedRandomSampler(
        weights=torch.DoubleTensor(sample_weights),
        num_samples=len(sample_weights),
        replacement=True,
    )
    return sampler, class_sample_count.tolist()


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
        nn.Dropout(0.35),
        nn.Linear(in_features, 256),
        nn.ReLU(inplace=True),
        nn.Dropout(0.25),
        nn.Linear(256, num_classes),
    )
    return model


def unfreeze_backbone(model, num_layers=7):
    """Unfreeze the last `num_layers` feature blocks for fine-tuning."""
    # MobileNetV2 has 19 inverted-residual blocks in model.features
    total = len(model.features)
    for i, block in enumerate(model.features):
        if i >= total - num_layers:
            for param in block.parameters():
                param.requires_grad = True


# ── Training loop ──────────────────────────────────────────────
def train_one_epoch(model, loader, criterion, optimizer, scaler):
    model.train()
    running_loss = 0.0
    correct = 0
    total = 0
    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad(set_to_none=True)
        with torch.cuda.amp.autocast(enabled=device.type == 'cuda'):
            outputs = model(images)
            loss = criterion(outputs, labels)

        scaler.scale(loss).backward()
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        scaler.step(optimizer)
        scaler.update()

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
        with torch.cuda.amp.autocast(enabled=device.type == 'cuda'):
            outputs = model(images)
            loss = criterion(outputs, labels)
        running_loss += loss.item() * images.size(0)
        _, preds = outputs.max(1)
        correct += preds.eq(labels).sum().item()
        total += labels.size(0)
    return running_loss / total, correct / total


# ── Main ───────────────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(description='Train plant disease model (PyTorch)')
    parser.add_argument('--dataset-dir', type=str, default=DATASET_DIR)
    parser.add_argument('--epochs', type=int, default=EPOCHS)
    parser.add_argument('--fine-tune-epochs', type=int, default=FINE_TUNE_EPOCHS)
    parser.add_argument('--batch-size', type=int, default=BATCH_SIZE)
    parser.add_argument('--lr', type=float, default=LR)
    parser.add_argument('--fine-tune-lr', type=float, default=FINE_TUNE_LR)
    parser.add_argument('--max-per-class', type=int, default=MAX_PER_CLASS)
    parser.add_argument('--patience', type=int, default=EARLY_STOPPING_PATIENCE)
    return parser.parse_args()


def main():
    args = parse_args()
    torch.manual_seed(SEED)
    np.random.seed(SEED)

    print("=" * 60)
    print("  PLANT DISEASE DETECTION — MODEL TRAINING (PyTorch)")
    print("=" * 60)
    print(f"  Device     : {device}")
    print(f"  Dataset    : {os.path.abspath(args.dataset_dir)}")
    print(f"  Image size : {IMG_SIZE}x{IMG_SIZE}")
    print(f"  Batch size : {args.batch_size}")
    print(f"  Epochs     : {args.epochs} + {args.fine_tune_epochs} fine-tune")
    print(f"  Classes    : {CLASS_NAMES}")
    print()

    # ── Load dataset ───────────────────────────────────────────
    print("[1/5] Loading dataset …")
    full_dataset = PlantDiseaseDataset(args.dataset_dir, transform=None, max_per_class=args.max_per_class)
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

    train_sampler, class_sample_count = build_weighted_sampler(full_dataset, train_ds.indices)
    train_loader = DataLoader(
        TransformSubset(train_ds, train_transform),
        batch_size=args.batch_size, sampler=train_sampler, num_workers=NUM_WORKERS,
    )
    val_loader = DataLoader(
        TransformSubset(val_ds, val_transform),
        batch_size=args.batch_size, shuffle=False, num_workers=NUM_WORKERS,
    )
    print(f"  Train: {n_train}  |  Val: {n_val}")
    print(f"  Train class counts: {class_sample_count}")

    # ── Create model ───────────────────────────────────────────
    print("\n[2/5] Creating MobileNetV2 (pretrained, head only) …")
    model = create_model(num_classes=len(CLASS_NAMES)).to(device)
    criterion = nn.CrossEntropyLoss(label_smoothing=0.05)
    optimizer = optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=args.lr,
        weight_decay=1e-4,
    )
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, args.epochs))
    scaler = torch.cuda.amp.GradScaler(enabled=device.type == 'cuda')

    # ── Phase 1: Train head ────────────────────────────────────
    print(f"\n[3/5] Phase 1 — Training classifier head ({args.epochs} epochs) …")
    best_acc = 0.0
    best_weights = None
    best_epoch = 0
    stagnant_epochs = 0
    for epoch in range(1, args.epochs + 1):
        t0 = time.time()
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer, scaler)
        val_loss, val_acc = evaluate(model, val_loader, criterion)
        scheduler.step()
        elapsed = time.time() - t0
        print(f"  Epoch {epoch:>2}/{args.epochs}  "
              f"train_loss={train_loss:.4f}  train_acc={train_acc:.4f}  "
              f"val_loss={val_loss:.4f}  val_acc={val_acc:.4f}  "
              f"({elapsed:.0f}s)")
        if val_acc > best_acc:
            best_acc = val_acc
            best_epoch = epoch
            best_weights = copy.deepcopy(model.state_dict())
            stagnant_epochs = 0
        else:
            stagnant_epochs += 1
            if stagnant_epochs >= args.patience:
                print(f"  Early stopping triggered in phase 1 (patience={args.patience}).")
                break

    model.load_state_dict(best_weights)
    print(f"  ✓ Best Phase-1 val_acc = {best_acc:.4f} (epoch {best_epoch})")

    # ── Phase 2: Fine-tune backbone ────────────────────────────
    print(f"\n[4/5] Phase 2 — Fine-tuning last 7 backbone blocks ({args.fine_tune_epochs} epochs) …")
    unfreeze_backbone(model, num_layers=7)
    optimizer_ft = optim.AdamW(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=args.fine_tune_lr,
        weight_decay=5e-5,
    )
    scheduler_ft = optim.lr_scheduler.CosineAnnealingLR(optimizer_ft, T_max=max(1, args.fine_tune_epochs))
    stagnant_epochs = 0

    for epoch in range(1, args.fine_tune_epochs + 1):
        t0 = time.time()
        train_loss, train_acc = train_one_epoch(model, train_loader, criterion, optimizer_ft, scaler)
        val_loss, val_acc = evaluate(model, val_loader, criterion)
        scheduler_ft.step()
        elapsed = time.time() - t0
        print(f"  Epoch {epoch:>2}/{args.fine_tune_epochs}  "
              f"train_loss={train_loss:.4f}  train_acc={train_acc:.4f}  "
              f"val_loss={val_loss:.4f}  val_acc={val_acc:.4f}  "
              f"({elapsed:.0f}s)")
        if val_acc > best_acc:
            best_acc = val_acc
            best_weights = copy.deepcopy(model.state_dict())
            stagnant_epochs = 0
        else:
            stagnant_epochs += 1
            if stagnant_epochs >= args.patience:
                print(f"  Early stopping triggered in phase 2 (patience={args.patience}).")
                break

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

    metrics_path = os.path.join(MODEL_DIR, 'training_metrics.json')
    with open(metrics_path, 'w') as f:
        json.dump(
            {
                'val_accuracy': best_acc,
                'train_samples': n_train,
                'val_samples': n_val,
                'img_size': IMG_SIZE,
                'batch_size': args.batch_size,
                'epochs_phase1': args.epochs,
                'epochs_phase2': args.fine_tune_epochs,
                'learning_rate': args.lr,
                'fine_tune_learning_rate': args.fine_tune_lr,
                'max_per_class': args.max_per_class,
                'class_names': CLASS_NAMES,
            },
            f,
            indent=2,
        )
    print(f"  ✓ Metrics saved to {metrics_path}")

    labels_path = os.path.join(MODEL_DIR, 'class_labels.json')
    with open(labels_path, 'w') as f:
        json.dump({str(i): c for i, c in enumerate(CLASS_NAMES)}, f, indent=2)
    print(f"  ✓ Labels saved to {labels_path}")

    print("\n" + "=" * 60)
    print(f"  TRAINING COMPLETE — Final val accuracy: {best_acc*100:.2f}%")
    print("=" * 60)


if __name__ == '__main__':
    main()

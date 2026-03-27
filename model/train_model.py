# Plant Disease Detection Model Training
# Optimized for Kaggle Dataset: bacterial-fungal-pests-healthy

import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import (
    Conv2D, MaxPooling2D, Flatten, Dense, Dropout, 
    BatchNormalization, GlobalAveragePooling2D
)
from tensorflow.keras.applications import MobileNetV2, ResNet50V2, EfficientNetB0
from tensorflow.keras.callbacks import (
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard
)
from tensorflow.keras.optimizers import Adam
from datetime import datetime

# Configuration
CONFIG = {
    'img_height': 224,
    'img_width': 224,
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'classes': ['Bacteria', 'Fungi', 'Healthy', 'Pests', 'Virus'],  # Dataset classes
    'model_type': 'efficientnet'  # Options: 'custom', 'mobilenet', 'resnet', 'efficientnet'
}


def create_custom_cnn(input_shape=(224, 224, 3), num_classes=5):
    """
    Create a custom CNN model for plant disease classification.
    Suitable for smaller datasets and faster training.
    """
    model = Sequential([
        # Block 1
        Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=input_shape),
        BatchNormalization(),
        Conv2D(32, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # Block 2
        Conv2D(64, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        Conv2D(64, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # Block 3
        Conv2D(128, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        Conv2D(128, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # Block 4
        Conv2D(256, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        Conv2D(256, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D((2, 2)),
        Dropout(0.25),
        
        # Classifier
        GlobalAveragePooling2D(),
        Dense(512, activation='relu'),
        BatchNormalization(),
        Dropout(0.5),
        Dense(256, activation='relu'),
        BatchNormalization(),
        Dropout(0.5),
        Dense(num_classes, activation='softmax')
    ])
    return model


def create_transfer_model(base_model_name='efficientnet', input_shape=(224, 224, 3), num_classes=5):
    """
    Create a transfer learning model using pre-trained networks.
    Recommended for better accuracy with limited data.
    """
    # Select base model
    if base_model_name == 'mobilenet':
        base_model = MobileNetV2(
            weights='imagenet',
            include_top=False,
            input_shape=input_shape
        )
    elif base_model_name == 'resnet':
        base_model = ResNet50V2(
            weights='imagenet',
            include_top=False,
            input_shape=input_shape
        )
    elif base_model_name == 'efficientnet':
        base_model = EfficientNetB0(
            weights='imagenet',
            include_top=False,
            input_shape=input_shape
        )
    else:
        raise ValueError(f"Unknown model: {base_model_name}")
    
    # Freeze base model layers
    base_model.trainable = False
    
    # Add custom classification head
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu')(x)
    x = BatchNormalization()(x)
    x = Dropout(0.5)(x)
    x = Dense(256, activation='relu')(x)
    x = BatchNormalization()(x)
    x = Dropout(0.3)(x)
    predictions = Dense(num_classes, activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    return model, base_model


def get_data_generators(data_dir, img_size=(224, 224), batch_size=32):
    """
    Create data generators with augmentation for training.
    Compatible with Kaggle dataset structure.
    """
    # Training data augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2,
        rotation_range=40,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        vertical_flip=True,
        fill_mode='nearest',
        brightness_range=[0.8, 1.2]
    )
    
    # Validation data (no augmentation)
    val_datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2
    )
    
    train_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='training',
        shuffle=True
    )
    
    val_generator = val_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='validation',
        shuffle=False
    )
    
    return train_generator, val_generator


def get_callbacks(model_save_path='plant_disease_model.h5'):
    """Configure training callbacks for optimal results."""
    callbacks = [
        # Save best model
        ModelCheckpoint(
            model_save_path,
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        # Early stopping
        EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        # Reduce learning rate on plateau
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.2,
            patience=5,
            min_lr=1e-7,
            verbose=1
        ),
        # TensorBoard logging
        TensorBoard(
            log_dir=f'logs/{datetime.now().strftime("%Y%m%d-%H%M%S")}',
            histogram_freq=1
        )
    ]
    return callbacks


def plot_training_history(history, save_path='training_history.png'):
    """Plot and save training metrics."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    
    # Accuracy plot
    axes[0].plot(history.history['accuracy'], label='Training Accuracy')
    axes[0].plot(history.history['val_accuracy'], label='Validation Accuracy')
    axes[0].set_title('Model Accuracy')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Accuracy')
    axes[0].legend()
    axes[0].grid(True)
    
    # Loss plot
    axes[1].plot(history.history['loss'], label='Training Loss')
    axes[1].plot(history.history['val_loss'], label='Validation Loss')
    axes[1].set_title('Model Loss')
    axes[1].set_xlabel('Epoch')
    axes[1].set_ylabel('Loss')
    axes[1].legend()
    axes[1].grid(True)
    
    plt.tight_layout()
    plt.savefig(save_path)
    plt.close()
    print(f"Training history saved to {save_path}")


def fine_tune_model(model, base_model, train_gen, val_gen, epochs=20, fine_tune_layers=50):
    """
    Fine-tune the model by unfreezing top layers of base model.
    """
    print(f"\nFine-tuning: Unfreezing top {fine_tune_layers} layers...")
    
    # Unfreeze top layers
    base_model.trainable = True
    for layer in base_model.layers[:-fine_tune_layers]:
        layer.trainable = False
    
    # Recompile with lower learning rate
    model.compile(
        optimizer=Adam(learning_rate=1e-5),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Fine-tune training
    history = model.fit(
        train_gen,
        epochs=epochs,
        validation_data=val_gen,
        callbacks=get_callbacks('plant_disease_model_finetuned.h5')
    )
    
    return history


def train_model(data_dir, config=None):
    """
    Main training function.
    
    Args:
        data_dir: Path to dataset directory (Kaggle: bacterial-fungal-pests-healthy)
        config: Optional configuration dictionary
    """
    if config is None:
        config = CONFIG
    
    print("=" * 60)
    print("PLANT DISEASE DETECTION - MODEL TRAINING")
    print("=" * 60)
    print(f"\nConfiguration:")
    for key, value in config.items():
        print(f"  {key}: {value}")
    print()
    
    # Create data generators
    print("Loading dataset...")
    train_gen, val_gen = get_data_generators(
        data_dir,
        img_size=(config['img_height'], config['img_width']),
        batch_size=config['batch_size']
    )
    
    num_classes = len(train_gen.class_indices)
    print(f"Found {train_gen.samples} training images")
    print(f"Found {val_gen.samples} validation images")
    print(f"Classes: {list(train_gen.class_indices.keys())}")
    
    # Save class indices for prediction
    class_indices = train_gen.class_indices
    class_labels = {v: k for k, v in class_indices.items()}
    with open('class_labels.json', 'w') as f:
        json.dump(class_labels, f, indent=2)
    print("Class labels saved to class_labels.json")
    
    # Create model
    print(f"\nCreating {config['model_type']} model...")
    if config['model_type'] == 'custom':
        model = create_custom_cnn(
            input_shape=(config['img_height'], config['img_width'], 3),
            num_classes=num_classes
        )
        base_model = None
    else:
        model, base_model = create_transfer_model(
            base_model_name=config['model_type'],
            input_shape=(config['img_height'], config['img_width'], 3),
            num_classes=num_classes
        )
    
    # Compile model
    model.compile(
        optimizer=Adam(learning_rate=config['learning_rate']),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    model.summary()
    
    # Train model
    print("\n" + "=" * 60)
    print("TRAINING PHASE 1: Feature Extraction")
    print("=" * 60)
    
    history = model.fit(
        train_gen,
        epochs=config['epochs'],
        validation_data=val_gen,
        callbacks=get_callbacks()
    )
    
    # Plot training history
    plot_training_history(history, 'training_history_phase1.png')
    
    # Fine-tune if using transfer learning
    if base_model is not None:
        print("\n" + "=" * 60)
        print("TRAINING PHASE 2: Fine-Tuning")
        print("=" * 60)
        
        history_ft = fine_tune_model(
            model, base_model, train_gen, val_gen,
            epochs=20, fine_tune_layers=50
        )
        plot_training_history(history_ft, 'training_history_phase2.png')
    
    # Final evaluation
    print("\n" + "=" * 60)
    print("FINAL EVALUATION")
    print("=" * 60)
    
    loss, accuracy = model.evaluate(val_gen)
    print(f"\nFinal Validation Loss: {loss:.4f}")
    print(f"Final Validation Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    
    # Save final model
    model.save('plant_disease_model_final.h5')
    print("\nModel saved to plant_disease_model_final.h5")
    
    return model, history


def download_kaggle_dataset():
    """
    Instructions for downloading the Kaggle dataset.
    """
    print("""
    ============================================================
    KAGGLE DATASET DOWNLOAD INSTRUCTIONS
    ============================================================
    
    Dataset: Plant Disease Classification (Bacteria, Fungi, Healthy, Virus, Pests)
    
    Option 1: Using Kaggle API
    --------------------------
    1. Install kaggle: pip install kaggle
    2. Set up API credentials (~/.kaggle/kaggle.json)
    3. Download your dataset and extract to: ../dataset/
    
    Option 2: Manual Download
    -------------------------
    1. Download dataset from the source
    2. Extract the zip file to: ../dataset/
    
    Expected folder structure:
    dataset/
    ├── Bacteria/
    │   └── *.jpg/png
    ├── Fungi/
    │   └── *.jpg/png
    ├── Healthy/
    │   └── *.jpg/png
    ├── Virus/
    │   └── *.jpg/png
    └── Pests/
        └── *.jpg/png
    
    ============================================================
    """)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Train Plant Disease Detection Model')
    parser.add_argument('--data-dir', type=str, default='../dataset',
                        help='Path to dataset directory (with Bacteria, Fungi, Healthy, Virus, Pests subfolders)')
    parser.add_argument('--model-type', type=str, default='efficientnet',
                        choices=['custom', 'mobilenet', 'resnet', 'efficientnet'],
                        help='Model architecture to use')
    parser.add_argument('--epochs', type=int, default=50,
                        help='Number of training epochs')
    parser.add_argument('--batch-size', type=int, default=32,
                        help='Training batch size')
    parser.add_argument('--download-instructions', action='store_true',
                        help='Show dataset download instructions')
    
    args = parser.parse_args()
    
    if args.download_instructions:
        download_kaggle_dataset()
    else:
        # Update config
        CONFIG['model_type'] = args.model_type
        CONFIG['epochs'] = args.epochs
        CONFIG['batch_size'] = args.batch_size
        
        # Check if dataset exists
        if not os.path.exists(args.data_dir):
            print(f"Error: Dataset directory '{args.data_dir}' not found!")
            download_kaggle_dataset()
        else:
            train_model(args.data_dir, CONFIG)

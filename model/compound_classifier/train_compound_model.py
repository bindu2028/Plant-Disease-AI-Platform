# Natural Drug Compound Classification Model
# For classifying compounds sourced from plants, fungi, bacteria, and virus-related treatments

import os
import json
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.models import Sequential, Model
from tensorflow.keras.layers import (
    Conv2D, MaxPooling2D, Dense, Dropout, 
    BatchNormalization, GlobalAveragePooling2D,
    Input, Concatenate, LSTM, Embedding
)
from tensorflow.keras.applications import EfficientNetB0, ResNet50V2
from tensorflow.keras.callbacks import (
    ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
)
from tensorflow.keras.optimizers import Adam

# Configuration for compound classification
COMPOUND_CONFIG = {
    'img_height': 224,
    'img_width': 224,
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    
    # Compound classification categories
    'source_classes': ['plant', 'fungi', 'bacteria', 'virus'],
    
    # Chemical compound types
    'compound_classes': [
        'alkaloid',
        'terpenoid', 
        'phenolic',
        'flavonoid',
        'glycoside',
        'peptide',
        'polyketide',
        'lipid',
        'other'
    ],
    
    # Bioactivity categories
    'bioactivity_classes': [
        'antimicrobial',
        'antifungal',
        'antiviral',
        'anticancer',
        'anti_inflammatory',
        'antioxidant',
        'immunomodulatory',
        'other'
    ]
}


def create_compound_classifier(input_shape=(224, 224, 3), config=None):
    """
    Create a multi-output CNN model for compound classification.
    
    Outputs:
        1. Source classification (plant/fungi/bacteria)
        2. Compound type classification
        3. Bioactivity prediction
    """
    if config is None:
        config = COMPOUND_CONFIG
    
    # Load pretrained base
    base_model = EfficientNetB0(
        weights='imagenet',
        include_top=False,
        input_shape=input_shape
    )
    base_model.trainable = False
    
    # Build model
    inputs = Input(shape=input_shape)
    x = base_model(inputs)
    x = GlobalAveragePooling2D()(x)
    
    # Shared dense layers
    shared = Dense(512, activation='relu')(x)
    shared = BatchNormalization()(shared)
    shared = Dropout(0.5)(shared)
    shared = Dense(256, activation='relu')(shared)
    shared = BatchNormalization()(shared)
    shared = Dropout(0.3)(shared)
    
    # Output 1: Source classification (plant/fungi/bacteria)
    source_output = Dense(128, activation='relu')(shared)
    source_output = Dense(
        len(config['source_classes']), 
        activation='softmax', 
        name='source'
    )(source_output)
    
    # Output 2: Compound type classification
    compound_output = Dense(128, activation='relu')(shared)
    compound_output = Dense(
        len(config['compound_classes']), 
        activation='softmax', 
        name='compound_type'
    )(compound_output)
    
    # Output 3: Bioactivity prediction (multi-label)
    bioactivity_output = Dense(128, activation='relu')(shared)
    bioactivity_output = Dense(
        len(config['bioactivity_classes']), 
        activation='sigmoid',  # Multi-label sigmoid
        name='bioactivity'
    )(bioactivity_output)
    
    model = Model(
        inputs=inputs, 
        outputs=[source_output, compound_output, bioactivity_output]
    )
    
    return model, base_model


def create_simple_compound_model(input_shape=(224, 224, 3), num_classes=3):
    """
    Create a simpler single-output model for source classification only.
    Use this when you have limited training data.
    """
    base_model = EfficientNetB0(
        weights='imagenet',
        include_top=False,
        input_shape=input_shape
    )
    base_model.trainable = False
    
    model = Sequential([
        base_model,
        GlobalAveragePooling2D(),
        Dense(256, activation='relu'),
        BatchNormalization(),
        Dropout(0.5),
        Dense(128, activation='relu'),
        BatchNormalization(),
        Dropout(0.3),
        Dense(num_classes, activation='softmax')
    ])
    
    return model


def compile_compound_model(model, learning_rate=0.001):
    """
    Compile the multi-output compound model with appropriate losses.
    """
    model.compile(
        optimizer=Adam(learning_rate=learning_rate),
        loss={
            'source': 'categorical_crossentropy',
            'compound_type': 'categorical_crossentropy',
            'bioactivity': 'binary_crossentropy'  # Multi-label
        },
        loss_weights={
            'source': 1.0,
            'compound_type': 1.0,
            'bioactivity': 0.5
        },
        metrics={
            'source': 'accuracy',
            'compound_type': 'accuracy',
            'bioactivity': 'binary_accuracy'
        }
    )
    return model


def get_compound_data_generator(data_dir, target_size=(224, 224), batch_size=32):
    """
    Create data generator for compound images.
    
    Expected directory structure:
    data_dir/
    ├── plant/
    │   └── *.jpg/png
    ├── fungi/
    │   └── *.jpg/png
    └── bacteria/
        └── *.jpg/png
    """
    datagen = ImageDataGenerator(
        rescale=1./255,
        validation_split=0.2,
        rotation_range=30,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.15,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest'
    )
    
    train_gen = datagen.flow_from_directory(
        data_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='training'
    )
    
    val_gen = datagen.flow_from_directory(
        data_dir,
        target_size=target_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='validation'
    )
    
    return train_gen, val_gen


def train_compound_model(data_dir, config=None, model_type='simple'):
    """
    Train the compound classification model.
    
    Args:
        data_dir: Path to dataset directory
        config: Configuration dictionary
        model_type: 'simple' for single-output or 'multi' for multi-output
    """
    if config is None:
        config = COMPOUND_CONFIG
    
    print("=" * 60)
    print("NATURAL COMPOUND CLASSIFIER - MODEL TRAINING")
    print("=" * 60)
    
    # Create data generators
    train_gen, val_gen = get_compound_data_generator(
        data_dir,
        target_size=(config['img_height'], config['img_width']),
        batch_size=config['batch_size']
    )
    
    num_classes = len(train_gen.class_indices)
    print(f"Found {train_gen.samples} training samples")
    print(f"Found {val_gen.samples} validation samples")
    print(f"Classes: {list(train_gen.class_indices.keys())}")
    
    # Save class labels
    class_labels = {v: k for k, v in train_gen.class_indices.items()}
    with open('compound_class_labels.json', 'w') as f:
        json.dump(class_labels, f, indent=2)
    
    # Create model
    if model_type == 'simple':
        model = create_simple_compound_model(
            input_shape=(config['img_height'], config['img_width'], 3),
            num_classes=num_classes
        )
        model.compile(
            optimizer=Adam(learning_rate=config['learning_rate']),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
    else:
        model, base_model = create_compound_classifier(
            input_shape=(config['img_height'], config['img_width'], 3),
            config=config
        )
        model = compile_compound_model(model, config['learning_rate'])
    
    model.summary()
    
    # Callbacks
    callbacks = [
        ModelCheckpoint(
            'compound_model.h5',
            monitor='val_accuracy' if model_type == 'simple' else 'val_source_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.2,
            patience=5,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # Train
    print("\nStarting training...")
    history = model.fit(
        train_gen,
        epochs=config['epochs'],
        validation_data=val_gen,
        callbacks=callbacks
    )
    
    # Save final model
    model.save('compound_model_final.h5')
    print("Model saved to compound_model_final.h5")
    
    return model, history


class CompoundPredictor:
    """Class for making compound predictions."""
    
    def __init__(self, model_path=None):
        self.model = None
        self.class_labels = None
        
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path):
        """Load trained model and class labels."""
        from tensorflow.keras.models import load_model
        
        self.model = load_model(model_path)
        
        # Load class labels
        labels_path = os.path.join(
            os.path.dirname(model_path),
            'compound_class_labels.json'
        )
        if os.path.exists(labels_path):
            with open(labels_path, 'r') as f:
                self.class_labels = {int(k): v for k, v in json.load(f).items()}
        else:
            self.class_labels = {0: 'plant', 1: 'fungi', 2: 'bacteria'}
    
    def preprocess(self, img_path, target_size=(224, 224)):
        """Preprocess image for prediction."""
        from tensorflow.keras.preprocessing import image
        
        img = image.load_img(img_path, target_size=target_size)
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = img_array / 255.0
        return img_array
    
    def predict(self, img_path):
        """
        Predict compound classification from image.
        
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            raise ValueError("Model not loaded. Call load_model() first.")
        
        processed_img = self.preprocess(img_path)
        predictions = self.model.predict(processed_img, verbose=0)
        
        # Handle single-output model
        if isinstance(predictions, np.ndarray):
            predicted_idx = np.argmax(predictions[0])
            source = self.class_labels.get(predicted_idx, f'class_{predicted_idx}')
            confidence = float(predictions[0][predicted_idx])
            
            all_predictions = {
                self.class_labels.get(i, f'class_{i}'): float(p)
                for i, p in enumerate(predictions[0])
            }
            
            result = {
                'source': source,
                'confidence': confidence,
                'all_predictions': all_predictions,
                'compound_type': self._infer_compound_type(source),
                'potential_applications': self._get_applications(source)
            }
        
        # Handle multi-output model
        else:
            source_pred, compound_pred, bioactivity_pred = predictions
            
            source_idx = np.argmax(source_pred[0])
            source = COMPOUND_CONFIG['source_classes'][source_idx]
            
            compound_idx = np.argmax(compound_pred[0])
            compound_type = COMPOUND_CONFIG['compound_classes'][compound_idx]
            
            # Get bioactivities above threshold
            bioactivities = [
                COMPOUND_CONFIG['bioactivity_classes'][i]
                for i, prob in enumerate(bioactivity_pred[0])
                if prob > 0.5
            ]
            
            result = {
                'source': source,
                'source_confidence': float(source_pred[0][source_idx]),
                'compound_type': compound_type,
                'compound_confidence': float(compound_pred[0][compound_idx]),
                'bioactivities': bioactivities,
                'all_source_predictions': {
                    cls: float(prob) 
                    for cls, prob in zip(COMPOUND_CONFIG['source_classes'], source_pred[0])
                },
                'all_compound_predictions': {
                    cls: float(prob)
                    for cls, prob in zip(COMPOUND_CONFIG['compound_classes'], compound_pred[0])
                },
                'all_bioactivity_scores': {
                    cls: float(prob)
                    for cls, prob in zip(COMPOUND_CONFIG['bioactivity_classes'], bioactivity_pred[0])
                }
            }
        
        return result
    
    def _infer_compound_type(self, source):
        """Infer likely compound type based on source."""
        compound_types = {
            'plant': 'alkaloid/terpenoid',
            'fungi': 'polyketide/peptide',
            'bacteria': 'peptide/polyketide',
            'virus': 'antiviral/resistance_inducer'
        }
        return compound_types.get(source.lower(), 'unknown')
    
    def _get_applications(self, source):
        """Get potential medical applications based on source."""
        applications = {
            'plant': [
                'Antimicrobial agents',
                'Anti-inflammatory compounds',
                'Antioxidants',
                'Traditional medicine'
            ],
            'fungi': [
                'Antibiotics (e.g., penicillin)',
                'Immunosuppressants',
                'Anticancer agents',
                'Cholesterol-lowering drugs'
            ],
            'bacteria': [
                'Antibiotics',
                'Enzyme inhibitors',
                'Probiotics',
                'Biosynthetic precursors'
            ],
            'virus': [
                'Antiviral treatments',
                'Systemic resistance inducers',
                'Vector management compounds',
                'Plant immunity elicitors'
            ]
        }
        return applications.get(source.lower(), ['Research applications'])


# Compound knowledge base
COMPOUND_INFO = {
    'plant': {
        'description': 'Plant-derived natural compounds',
        'examples': [
            'Alkaloids (morphine, quinine)',
            'Terpenoids (artemisinin)',
            'Flavonoids (quercetin)',
            'Glycosides (digoxin)'
        ],
        'research_areas': [
            'Ethnobotany',
            'Phytochemistry',
            'Natural product chemistry'
        ]
    },
    'fungi': {
        'description': 'Fungal-derived bioactive compounds',
        'examples': [
            'Penicillin (antibiotics)',
            'Lovastatin (statins)',
            'Cyclosporine (immunosuppressant)',
            'Ergot alkaloids'
        ],
        'research_areas': [
            'Mycology',
            'Fermentation technology',
            'Industrial microbiology'
        ]
    },
    'bacteria': {
        'description': 'Bacterial natural products',
        'examples': [
            'Streptomycin (antibiotics)',
            'Vancomycin (glycopeptide)',
            'Daptomycin (lipopeptide)',
            'Bleomycin (anticancer)'
        ],
        'research_areas': [
            'Microbiology',
            'Genome mining',
            'Secondary metabolite biosynthesis'
        ]
    },
    'virus': {
        'description': 'Virus-related compounds and antiviral agents',
        'examples': [
            'Ribavirin (broad-spectrum antiviral)',
            'Oseltamivir (neuraminidase inhibitor)',
            'Salicylic acid (systemic acquired resistance)',
            'Chitosan (antiviral elicitor)'
        ],
        'research_areas': [
            'Plant virology',
            'Antiviral drug discovery',
            'Induced plant immunity',
            'Virus-vector management'
        ]
    }
}


def get_compound_info(source):
    """Get detailed information about compound source."""
    return COMPOUND_INFO.get(source.lower(), {
        'description': 'Unknown compound source',
        'examples': [],
        'research_areas': []
    })


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Compound Classifier Training/Prediction')
    subparsers = parser.add_subparsers(dest='command')
    
    # Train command
    train_parser = subparsers.add_parser('train', help='Train the model')
    train_parser.add_argument('--data-dir', type=str, required=True,
                              help='Path to training data')
    train_parser.add_argument('--epochs', type=int, default=50)
    train_parser.add_argument('--batch-size', type=int, default=32)
    
    # Predict command
    predict_parser = subparsers.add_parser('predict', help='Make predictions')
    predict_parser.add_argument('image', type=str, help='Path to image')
    predict_parser.add_argument('--model', type=str, default='compound_model.h5')
    
    args = parser.parse_args()
    
    if args.command == 'train':
        COMPOUND_CONFIG['epochs'] = args.epochs
        COMPOUND_CONFIG['batch_size'] = args.batch_size
        train_compound_model(args.data_dir, COMPOUND_CONFIG)
    
    elif args.command == 'predict':
        predictor = CompoundPredictor(args.model)
        result = predictor.predict(args.image)
        
        print("\n" + "=" * 50)
        print("COMPOUND CLASSIFICATION RESULT")
        print("=" * 50)
        print(f"\nSource: {result['source'].upper()}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Compound Type: {result['compound_type']}")
        print(f"\nPotential Applications:")
        for app in result.get('potential_applications', []):
            print(f"  - {app}")
        
        info = get_compound_info(result['source'])
        print(f"\nExamples from this source:")
        for ex in info['examples'][:3]:
            print(f"  - {ex}")
        print("=" * 50)
    
    else:
        parser.print_help()

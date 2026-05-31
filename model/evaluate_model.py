#!/usr/bin/env python3
"""
Model Evaluation Script - Generate Classification Report
Evaluates the trained plant disease model against the dataset
"""

import os
import json
import torch
import numpy as np
from pathlib import Path
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    accuracy_score,
    precision_recall_fscore_support
)
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
import warnings
warnings.filterwarnings('ignore')

# Import model prediction function
from predict import load_disease_model, predict_disease, load_class_labels


def get_dataset_samples(dataset_dir, img_extensions=('.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG')):
    """
    Load all image paths from dataset directory organized by class folders.
    
    Args:
        dataset_dir: Path to dataset (e.g., '../dataset')
        
    Returns:
        dict: {class_name: [image_paths]}
    """
    dataset_dict = {}
    dataset_path = Path(dataset_dir)
    
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")
    
    for class_folder in dataset_path.iterdir():
        if class_folder.is_dir():
            class_name = class_folder.name
            images = []
            
            for img_file in class_folder.glob('*'):
                if img_file.suffix in img_extensions and img_file.is_file():
                    images.append(str(img_file))
            
            if images:
                dataset_dict[class_name] = images
                print(f"  {class_name}: {len(images)} images")
    
    return dataset_dict


def evaluate_model(model, dataset_dict, class_labels=None, max_samples_per_class=None):
    """
    Evaluate model on dataset and collect predictions.
    
    Args:
        model: Loaded PyTorch model
        dataset_dict: {class_name: [image_paths]}
        class_labels: Class label mapping
        max_samples_per_class: Limit samples per class for faster evaluation
        
    Returns:
        dict: {true_labels, predicted_labels, all_predictions, errors}
    """
    if class_labels is None:
        class_labels = load_class_labels()
    
    true_labels = []
    predicted_labels = []
    confidences = []
    errors = []
    
    total_samples = sum(len(imgs) for imgs in dataset_dict.values())
    processed = 0
    
    print(f"\nEvaluating {total_samples} samples...")
    print("-" * 60)
    
    for true_class, image_paths in sorted(dataset_dict.items()):
        # Limit samples if requested
        if max_samples_per_class:
            image_paths = image_paths[:max_samples_per_class]
        
        correct_in_class = 0
        total_in_class = len(image_paths)
        
        for img_path in image_paths:
            try:
                # Get prediction
                result = predict_disease(model, img_path, class_labels)
                predicted_class = result['disease']
                confidence = result['confidence']
                
                # Track results
                true_labels.append(true_class)
                predicted_labels.append(predicted_class)
                confidences.append(confidence)
                
                if predicted_class == true_class:
                    correct_in_class += 1
                
                processed += 1
                if processed % 50 == 0:
                    print(f"  Processed: {processed}/{total_samples}")
                    
            except Exception as e:
                errors.append({
                    'image': img_path,
                    'error': str(e),
                    'true_class': true_class
                })
                print(f"  Error on {img_path}: {e}")
        
        class_acc = correct_in_class / total_in_class if total_in_class > 0 else 0
        print(f"  {true_class}: {correct_in_class}/{total_in_class} correct ({class_acc*100:.1f}%)")
    
    return {
        'true_labels': true_labels,
        'predicted_labels': predicted_labels,
        'confidences': confidences,
        'errors': errors
    }


def generate_report(eval_results, output_dir='evaluation_results'):
    """
    Generate and save classification report.
    
    Args:
        eval_results: Dictionary with true and predicted labels
        output_dir: Directory to save reports
    """
    os.makedirs(output_dir, exist_ok=True)
    
    true_labels = eval_results['true_labels']
    predicted_labels = eval_results['predicted_labels']
    confidences = eval_results['confidences']
    
    # Calculate metrics
    accuracy = accuracy_score(true_labels, predicted_labels)
    
    # Get unique classes in order
    classes = sorted(set(true_labels + predicted_labels))
    
    # Generate classification report
    report = classification_report(
        true_labels, 
        predicted_labels,
        labels=classes,
        target_names=classes,
        output_dict=False,
        zero_division=0
    )
    
    report_dict = classification_report(
        true_labels,
        predicted_labels,
        labels=classes,
        target_names=classes,
        output_dict=True,
        zero_division=0
    )
    
    # Print report
    print("\n" + "=" * 80)
    print("CLASSIFICATION REPORT")
    print("=" * 80)
    print(f"\nOverall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)\n")
    print(report)
    
    # Save text report
    report_path = os.path.join(output_dir, 'classification_report.txt')
    with open(report_path, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("PLANT DISEASE DETECTION - MODEL CLASSIFICATION REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)\n\n")
        f.write(report)
        f.write(f"\n\nTotal Samples Evaluated: {len(true_labels)}\n")
        f.write(f"Errors: {len(eval_results['errors'])}\n")
        if eval_results['errors']:
            f.write("\nErrors Details:\n")
            for err in eval_results['errors'][:10]:  # Show first 10 errors
                f.write(f"  - {err['image']}: {err['error']}\n")
    
    print(f"\nReport saved to: {report_path}")
    
    # Save JSON report
    json_path = os.path.join(output_dir, 'classification_report.json')
    with open(json_path, 'w') as f:
        json.dump(report_dict, f, indent=2)
    print(f"JSON report saved to: {json_path}")
    
    return report_dict, accuracy


def plot_confusion_matrix(true_labels, predicted_labels, classes, output_dir='evaluation_results'):
    """Plot and save confusion matrix."""
    cm = confusion_matrix(true_labels, predicted_labels, labels=classes)
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(
        cm,
        annot=True,
        fmt='d',
        cmap='Blues',
        xticklabels=classes,
        yticklabels=classes,
        cbar_kws={'label': 'Count'}
    )
    plt.title('Confusion Matrix - Plant Disease Detection', fontsize=14, fontweight='bold')
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    cm_path = os.path.join(output_dir, 'confusion_matrix.png')
    plt.savefig(cm_path, dpi=300, bbox_inches='tight')
    print(f"Confusion matrix saved to: {cm_path}")
    plt.close()


def plot_confidence_distribution(confidences, predicted_labels, classes, output_dir='evaluation_results'):
    """Plot confidence distribution by class."""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes = axes.flatten()
    
    for idx, class_name in enumerate(classes):
        class_confs = [conf for pred, conf in zip(predicted_labels, confidences) if pred == class_name]
        
        if class_confs:
            axes[idx].hist(class_confs, bins=20, color='steelblue', edgecolor='black', alpha=0.7)
            axes[idx].set_title(f'{class_name}\n(n={len(class_confs)})', fontweight='bold')
            axes[idx].set_xlabel('Confidence Score')
            axes[idx].set_ylabel('Frequency')
            axes[idx].set_xlim([0, 1])
            axes[idx].axvline(np.mean(class_confs), color='red', linestyle='--', linewidth=2, label=f'Mean: {np.mean(class_confs):.2f}')
            axes[idx].legend()
    
    # Hide extra subplot
    axes[-1].set_visible(False)
    
    plt.tight_layout()
    conf_path = os.path.join(output_dir, 'confidence_distribution.png')
    plt.savefig(conf_path, dpi=300, bbox_inches='tight')
    print(f"Confidence distribution plot saved to: {conf_path}")
    plt.close()


def plot_per_class_metrics(report_dict, classes, output_dir='evaluation_results'):
    """Plot per-class precision, recall, F1-score."""
    metrics_data = {class_name: report_dict[class_name] for class_name in classes if class_name in report_dict}
    
    precision_scores = [metrics_data[c]['precision'] for c in classes]
    recall_scores = [metrics_data[c]['recall'] for c in classes]
    f1_scores = [metrics_data[c]['f1-score'] for c in classes]
    
    x = np.arange(len(classes))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    ax.bar(x - width, precision_scores, width, label='Precision', alpha=0.8)
    ax.bar(x, recall_scores, width, label='Recall', alpha=0.8)
    ax.bar(x + width, f1_scores, width, label='F1-Score', alpha=0.8)
    
    ax.set_xlabel('Disease Class', fontweight='bold')
    ax.set_ylabel('Score', fontweight='bold')
    ax.set_title('Per-Class Performance Metrics', fontweight='bold', fontsize=14)
    ax.set_xticks(x)
    ax.set_xticklabels(classes, rotation=45, ha='right')
    ax.set_ylim([0, 1.05])
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    metrics_path = os.path.join(output_dir, 'per_class_metrics.png')
    plt.savefig(metrics_path, dpi=300, bbox_inches='tight')
    print(f"Per-class metrics plot saved to: {metrics_path}")
    plt.close()


def main():
    """Main evaluation function."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Evaluate Plant Disease Detection Model')
    parser.add_argument('--dataset-dir', type=str, default='../dataset',
                        help='Path to dataset directory')
    parser.add_argument('--model-path', type=str, default='plant_disease_model.pth',
                        help='Path to trained model')
    parser.add_argument('--output-dir', type=str, default='evaluation_results',
                        help='Directory to save evaluation results')
    parser.add_argument('--max-samples', type=int, default=None,
                        help='Max samples per class to evaluate (for faster testing)')
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("PLANT DISEASE DETECTION MODEL - EVALUATION")
    print("=" * 80)
    
    # Load model
    print(f"\nLoading model from: {args.model_path}")
    try:
        model = load_disease_model(args.model_path)
        print("✓ Model loaded successfully")
    except Exception as e:
        print(f"✗ Failed to load model: {e}")
        return
    
    # Load dataset
    print(f"\nLoading dataset from: {args.dataset_dir}")
    try:
        dataset_dict = get_dataset_samples(args.dataset_dir)
        if not dataset_dict:
            print("✗ No dataset found!")
            return
        print(f"✓ Found {len(dataset_dict)} classes")
    except Exception as e:
        print(f"✗ Failed to load dataset: {e}")
        return
    
    # Evaluate model
    print("\n" + "=" * 80)
    eval_results = evaluate_model(model, dataset_dict, max_samples_per_class=args.max_samples)
    
    # Generate report
    print("\n" + "=" * 80)
    classes = sorted(set(eval_results['true_labels'] + eval_results['predicted_labels']))
    report_dict, accuracy = generate_report(eval_results, args.output_dir)
    
    # Generate plots
    print("\nGenerating plots...")
    plot_confusion_matrix(
        eval_results['true_labels'],
        eval_results['predicted_labels'],
        classes,
        args.output_dir
    )
    plot_confidence_distribution(
        eval_results['confidences'],
        eval_results['predicted_labels'],
        classes,
        args.output_dir
    )
    plot_per_class_metrics(report_dict, classes, args.output_dir)
    
    # Summary
    print("\n" + "=" * 80)
    print("EVALUATION COMPLETE")
    print("=" * 80)
    print(f"Results saved to: {args.output_dir}/")
    print("\nGenerated files:")
    print(f"  - classification_report.txt (detailed text report)")
    print(f"  - classification_report.json (machine-readable report)")
    print(f"  - confusion_matrix.png (confusion matrix heatmap)")
    print(f"  - confidence_distribution.png (confidence scores by class)")
    print(f"  - per_class_metrics.png (precision/recall/F1 per class)")
    print("=" * 80)


if __name__ == "__main__":
    main()

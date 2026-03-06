#!/usr/bin/env python3
"""
Test script for Crisis Classification Model Service

Tests the classifier locally without needing the FastAPI server running.
Run with: python test_classifier.py

This loads the model and tests it with sample crisis articles.
"""

import time
import sys
from typing import List, Tuple

# Test data: (text, expected_label)
TEST_CASES: List[Tuple[str, str]] = [
    (
        "Severe flooding has displaced thousands in Bangladesh. Heavy monsoon rains "
        "have caused rivers to overflow and destroyed thousands of homes.",
        "natural disaster"
    ),
    (
        "A new strain of influenza virus is spreading rapidly across multiple continents. "
        "Many hospitals are overwhelmed with patients. Health officials declare a pandemic.",
        "disease outbreak"
    ),
    (
        "Massive protests erupt in the capital as citizens demand political reforms. "
        "Police clash with demonstrators as tensions escalate.",
        "political unrest"
    ),
    (
        "Stock markets plummet 40% as recession looms. Unemployment hits 15% as companies "
        "announce mass layoffs. Central banks cut interest rates.",
        "economic crisis"
    ),
    (
        "Armed conflict intensifies along regional borders. Military forces exchange fire. "
        "Thousands of civilians flee combat zones.",
        "conflict or war"
    ),
    (
        "Severe drought conditions persist across the Sahel region. Crop failures threaten "
        "millions with food shortages. International aid is mobilized.",
        "food crisis"
    ),
]


def test_classifier():
    """Test the classifier with sample crisis articles."""
    print("=" * 70)
    print("Crisis Classification Model - Test Suite")
    print("=" * 70)
    print()
    
    # Import and initialize classifier
    print("Loading model...")
    try:
        from classifier import get_classifier
        classifier = get_classifier()
        print("✓ Model loaded successfully")
        print()
    except Exception as e:
        print(f"✗ Failed to load model: {str(e)}")
        sys.exit(1)
    
    # Print model info
    info = classifier.get_info()
    print(f"Model: {info['model_name']}")
    print(f"Device: {info['device']}")
    print(f"Categories: {len(info['labels'])}")
    print()
    
    # Run tests
    print("-" * 70)
    print("Test Results")
    print("-" * 70)
    
    correct = 0
    total = len(TEST_CASES)
    
    for i, (text, expected_label) in enumerate(TEST_CASES, 1):
        print(f"\nTest {i}/{total}")
        print(f"Text: {text[:60]}...")
        print(f"Expected: {expected_label}")
        
        try:
            result = classifier.classify(text)
            predicted_label = result["label"]
            confidence = result["confidence"]
            processing_time = result["processing_time_ms"]
            
            is_correct = predicted_label.lower() == expected_label.lower()
            correct += is_correct
            
            status = "✓ PASS" if is_correct else "✗ FAIL"
            print(f"Predicted: {predicted_label} ({confidence:.2f})")
            print(f"Time: {processing_time:.2f}ms")
            print(f"Result: {status}")
            
            if not is_correct:
                print("Scores:")
                for label, score in sorted(
                    result["all_scores"].items(),
                    key=lambda x: x[1],
                    reverse=True
                ):
                    print(f"  - {label}: {score:.2f}")
        
        except Exception as e:
            print(f"✗ Error: {str(e)}")
    
    # Summary
    print()
    print("-" * 70)
    print("Summary")
    print("-" * 70)
    accuracy = (correct / total) * 100
    print(f"Passed: {correct}/{total} ({accuracy:.1f}%)")
    
    if accuracy >= 80:
        print("✓ Model performance is good!")
    elif accuracy >= 60:
        print("⚠ Model performance is acceptable")
    else:
        print("✗ Model performance is poor")
    
    print()
    return 0 if accuracy >= 60 else 1


def test_batch_classification():
    """Test batch classification functionality."""
    print("\n" + "=" * 70)
    print("Batch Classification Test")
    print("=" * 70)
    print()
    
    try:
        from classifier import get_classifier
        classifier = get_classifier()
        
        texts = [
            "Earthquake of magnitude 7.5 strikes coastal region, killing thousands.",
            "Stock market crashes as investors panic.",
            "Cholera outbreak reported in refugee camp.",
        ]
        
        print("Classifying 3 articles in batch...")
        start_time = time.time()
        results = classifier.batch_classify(texts)
        elapsed = (time.time() - start_time) * 1000
        
        for i, (text, result) in enumerate(zip(texts, results), 1):
            print(f"\n{i}. {text[:50]}...")
            print(f"   → {result['label']} ({result['confidence']:.2f})")
        
        avg_time = elapsed / len(texts)
        print(f"\nTotal time: {elapsed:.2f}ms ({avg_time:.2f}ms per article)")
        
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return 1
    
    return 0


def test_edge_cases():
    """Test edge cases and error handling."""
    print("\n" + "=" * 70)
    print("Edge Cases Test")
    print("=" * 70)
    print()
    
    try:
        from classifier import get_classifier
        classifier = get_classifier()
        
        # Test 1: Very short text
        print("Test 1: Very short text")
        try:
            result = classifier.classify("Crisis")
            print(f"  ✗ Should have failed but got: {result['label']}")
        except ValueError as e:
            print(f"  ✓ Correctly rejected: {str(e)}")
        
        # Test 2: Very long text (should be truncated)
        print("\nTest 2: Very long text")
        long_text = "disaster " * 1000
        result = classifier.classify(long_text)
        print(f"  ✓ Handled long text: {result['label']} ({result['processing_time_ms']:.2f}ms)")
        
        # Test 3: Special characters
        print("\nTest 3: Special characters")
        special_text = "Flood damage: $1.2B 🌊 کراچی میں سیلاب"
        result = classifier.classify(special_text)
        print(f"  ✓ Handled special chars: {result['label']}")
        
        # Test 4: Empty/None (should fail)
        print("\nTest 4: Empty text handling")
        try:
            result = classifier.classify("")
            print(f"  ✗ Should have failed but got: {result['label']}")
        except ValueError:
            print(f"  ✓ Correctly rejected empty text")
        
    except Exception as e:
        print(f"✗ Unexpected error: {str(e)}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit_code = 0
    
    try:
        # Run all tests
        exit_code |= test_classifier()
        exit_code |= test_batch_classification()
        exit_code |= test_edge_cases()
        
        print("\n" + "=" * 70)
        if exit_code == 0:
            print("✓ All tests completed successfully!")
        else:
            print("⚠ Some tests failed or had warnings")
        print("=" * 70)
        
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        exit_code = 130
    except Exception as e:
        print(f"\n\n✗ Critical error: {str(e)}")
        exit_code = 1
    
    sys.exit(exit_code)

#!/usr/bin/env python3
"""
Script to show MicroLlama model location and details
"""

import os
from transformers import AutoTokenizer, LlamaForCausalLM

def show_model_location():
    """Show where the MicroLlama model is saved"""
    
    print("=== MicroLlama Model Location ===\n")
    
    # Get Hugging Face cache directory
    cache_dir = os.path.expanduser('~/.cache/huggingface/hub')
    print(f"Hugging Face cache directory: {cache_dir}")
    
    # MicroLlama specific path
    model_cache_path = os.path.join(cache_dir, 'models--keeeeenw--MicroLlama')
    print(f"MicroLlama cache path: {model_cache_path}")
    print(f"Cache exists: {os.path.exists(model_cache_path)}")
    
    if os.path.exists(model_cache_path):
        print("\nCache directory contents:")
        for item in os.listdir(model_cache_path):
            item_path = os.path.join(model_cache_path, item)
            if os.path.isdir(item_path):
                print(f"  [DIR]  {item}/")
            else:
                print(f"  [FILE] {item}")
        
        # Check snapshots directory for actual model files
        snapshots_path = os.path.join(model_cache_path, 'snapshots')
        if os.path.exists(snapshots_path):
            print(f"\nSnapshots directory: {snapshots_path}")
            snapshots = os.listdir(snapshots_path)
            if snapshots:
                latest_snapshot = snapshots[0]  # Usually the first/latest
                snapshot_path = os.path.join(snapshots_path, latest_snapshot)
                print(f"Latest snapshot: {latest_snapshot}")
                print(f"Snapshot path: {snapshot_path}")
                
                print("\nModel files in snapshot:")
                for item in os.listdir(snapshot_path):
                    item_path = os.path.join(snapshot_path, item)
                    size = os.path.getsize(item_path) if os.path.isfile(item_path) else 0
                    size_mb = size / (1024 * 1024)
                    print(f"  [FILE] {item} ({size_mb:.1f} MB)")
    
    print("\n=== Model Information ===")
    try:
        # Load tokenizer to get model info
        tokenizer = AutoTokenizer.from_pretrained('keeeeenw/MicroLlama')
        print(f"Model name: {tokenizer.name_or_path}")
        print(f"Tokenizer class: {tokenizer.__class__.__name__}")
        print(f"Vocab size: {tokenizer.vocab_size}")
        
        # Try to get model size info
        model = LlamaForCausalLM.from_pretrained('keeeeenw/MicroLlama')
        print(f"Model class: {model.__class__.__name__}")
        
        # Count parameters
        total_params = sum(p.numel() for p in model.parameters())
        print(f"Total parameters: {total_params:,} ({total_params/1e6:.1f}M)")
        
    except Exception as e:
        print(f"Error loading model: {e}")
    
    print("\n=== Cache Management ===")
    print("To clear the model cache:")
    print(f"  Remove directory: {model_cache_path}")
    print("To change cache location:")
    print("  Set HF_HOME environment variable")
    print("  Example: export HF_HOME=/path/to/new/cache")

if __name__ == "__main__":
    show_model_location()

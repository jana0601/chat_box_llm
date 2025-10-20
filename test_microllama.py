#!/usr/bin/env python3
"""
Test script for MicroLlama integration
"""

import os
import sys

# Set environment variables for MicroLlama
os.environ['USE_LOCAL_MODEL'] = 'true'
os.environ['LOCAL_MODEL_NAME'] = 'keeeeenw/MicroLlama'

def test_microllama():
    """Test MicroLlama integration"""
    print("Testing MicroLlama integration...")
    
    try:
        from bot import ChatBot
        
        print("Initializing ChatBot with MicroLlama...")
        bot = ChatBot()
        
        print("Testing response generation...")
        test_messages = [
            "Hello!",
            "How are you?",
            "What's the weather like?",
            "Tell me a joke",
            "What can you help me with?"
        ]
        
        for message in test_messages:
            print(f"\nUser: {message}")
            response = bot.generate_response(message)
            print(f"Bot: {response}")
            
    except Exception as e:
        print(f"Error: {e}")
        return False
    
    print("\nMicroLlama integration test completed successfully!")
    return True

if __name__ == "__main__":
    success = test_microllama()
    sys.exit(0 if success else 1)

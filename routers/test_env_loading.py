# test_env_loading.py
import os
from dotenv import load_dotenv

print("🧪 Testing Environment Loading...")
print("=" * 50)

# Load from project root .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
print(f"GROQ_API_KEY from .env: {'✅ FOUND' if api_key else '❌ NOT FOUND'}")
if api_key:
    print(f"Key length: {len(api_key)}")
    print(f"Key preview: {api_key[:8]}...{api_key[-4:]}")
    
    # Test Groq import
    try:
        from groq import Groq
        print("✅ Groq module imported successfully")
        
        # Test client creation
        client = Groq(api_key=api_key)
        print("✅ Groq client created successfully")
        
        # Test API call
        response = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "user", "content": "Say 'TEST SUCCESS'"}],
            max_tokens=10
        )
        print("✅ Groq API call successful!")
        print(f"Response: {response.choices[0].message.content}")
        
    except Exception as e:
        print(f"❌ Groq test failed: {e}")
else:
    print("💡 Make sure your .env file is in the project root with GROQ_API_KEY=your_key")

print("=" * 50)
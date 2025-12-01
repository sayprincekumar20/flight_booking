# check_groq_setup.py
import os
import sys
from groq import Groq

def check_groq_environment():
    print("🔍 Checking Groq API Key Configuration...")
    print("=" * 50)
    
    # Check if GROQ_API_KEY exists in environment
    api_key = os.getenv("GROQ_API_KEY")
    
    if api_key:
        print("✅ GROQ_API_KEY found in environment variables")
        print(f"   Key length: {len(api_key)} characters")
        print(f"   Key starts with: {api_key[:10]}...")
    else:
        print("❌ GROQ_API_KEY not found in environment variables")
        print("   Please set it using:")
        print("   Windows: set GROQ_API_KEY=your_key_here")
        print("   Linux/Mac: export GROQ_API_KEY=your_key_here")
        return False
    
    # Test Groq client initialization
    print("\n🧪 Testing Groq Client Initialization...")
    try:
        client = Groq(api_key=api_key)
        print("✅ Groq client initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize Groq client: {e}")
        return False
    
    # Test API call
    print("\n🚀 Testing Groq API Call...")
    try:
        response = client.chat.completions.create(
            model="mixtral-8x7b-32768",
            messages=[{"role": "user", "content": "Say 'Hello World' in JSON format: {'message': 'Hello World'}"}],
            max_tokens=50
        )
        print("✅ Groq API call successful!")
        print(f"   Response: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"❌ Groq API call failed: {e}")
        return False

def check_environment_files():
    print("\n📁 Checking Environment Files...")
    print("=" * 50)
    
    env_files = ['.env', '.env.local', '.env.production']
    
    for env_file in env_files:
        if os.path.exists(env_file):
            print(f"✅ Found {env_file}")
            try:
                with open(env_file, 'r') as f:
                    content = f.read()
                    if 'GROQ_API_KEY' in content:
                        print(f"   ✅ GROQ_API_KEY found in {env_file}")
                        # Show the line (masking the key)
                        for line in content.split('\n'):
                            if 'GROQ_API_KEY' in line:
                                parts = line.split('=')
                                if len(parts) >= 2:
                                    key_value = parts[1]
                                    masked_key = key_value[:4] + '*' * (len(key_value) - 8) + key_value[-4:] if len(key_value) > 8 else '***'
                                    print(f"   📝 Line: {parts[0]}={masked_key}")
                    else:
                        print(f"   ❌ GROQ_API_KEY not found in {env_file}")
            except Exception as e:
                print(f"   ❌ Error reading {env_file}: {e}")
        else:
            print(f"❌ {env_file} not found")

def check_current_environment():
    print("\n🌍 Current Environment Variables...")
    print("=" * 50)
    
    # List all environment variables that might contain API keys
    api_key_vars = [var for var in os.environ if 'API' in var.upper() or 'KEY' in var.upper()]
    
    if api_key_vars:
        print("Found these API/key related environment variables:")
        for var in api_key_vars:
            value = os.environ[var]
            masked_value = value[:4] + '*' * (len(value) - 8) + value[-4:] if len(value) > 8 else '***'
            print(f"   {var}: {masked_value}")
    else:
        print("No API/key related environment variables found")

if __name__ == "__main__":
    print("Groq API Key Diagnostic Tool")
    print("=" * 50)
    
    check_environment_files()
    check_current_environment()
    success = check_groq_environment()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 All checks passed! Your Groq API key is working correctly.")
    else:
        print("💡 Troubleshooting tips:")
        print("   1. Get your API key from: https://console.groq.com/keys")
        print("   2. Set it temporarily: set GROQ_API_KEY=your_key_here")
        print("   3. Or create a .env file with: GROQ_API_KEY=your_key_here")
        print("   4. Restart your application after setting the key")
    
    # Wait for user input before closing
    input("\nPress Enter to exit...")
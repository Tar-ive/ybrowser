#!/usr/bin/env python3
"""
Simple YC Application - Minimal Token Usage
Just login with tarive22@gmail.com and apply to companies
"""

import os
from dotenv import load_dotenv

load_dotenv()

# Fixed credentials
YC_EMAIL = "tarive22@gmail.com" 
YC_PASSWORD = os.getenv('YC_PASSWORD')  # Set this in your .env file

BROWSERUSE_API_KEY = os.getenv('BROWSERUSE_API_KEY')

if not all([BROWSERUSE_API_KEY, YC_PASSWORD]):
    print("❌ Missing credentials!")
    print("Required in .env file:")
    print("  BROWSERUSE_API_KEY=your_key")
    print("  YC_PASSWORD=your_password")
    exit(1)

try:
    from browser_use_sdk import BrowserUse
except ImportError:
    print("❌ Run: source yc_env/bin/activate")
    exit(1)

def simple_yc_application():
    """Simple YC login and application - minimal workflow"""
    
    client = BrowserUse(api_key=BROWSERUSE_API_KEY)
    
    # Ultra-simple prompt - minimal tokens
    simple_prompt = f"""
Login to YC job board and apply to software engineering internships.

1. Go to https://account.ycombinator.com/
2. Login: {YC_EMAIL} / {YC_PASSWORD}
3. Go to https://www.workatastartup.com/jobs
4. Find software engineering internships
5. Apply to Browser Use and similar YC startups

Application message: "Hi! I'm Saksham, a CS student at Texas State. I build AI systems and work on ML optimization. Excited to contribute to YC startups!"

Be efficient - just login and apply to relevant positions.
    """
    
    print(f"🚀 Simple YC Application")
    print(f"📧 Email: {YC_EMAIL}")
    print(f"🎯 Goal: Login and apply to internships")
    print()
    
    try:
        # Create minimal task
        task = client.tasks.create_task(
            task=simple_prompt,
            llm="claude-sonnet-4-20250514", 
            start_url="https://account.ycombinator.com/",
            max_steps=20,  # Keep it short
            thinking=False,  # Save tokens
            vision=True,
            highlight_elements=False  # Save tokens
        )
        
        print(f"✅ Task created: {task.id}")
        print(f"⏰ Running simple workflow...")
        
        # Monitor briefly
        for step in task.stream():
            print(f"  • {step.description}")
        
        result = task.complete()
        
        print(f"\n🎯 Result: {result.status}")
        print(f"📊 Steps: {len(result.steps)}")
        
        if result.status == 'finished':
            print("🎉 SUCCESS! Applications submitted")
        else:
            print(f"⚠️ Status: {result.status}")
            
        return result.status == 'finished'
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🎯 Simple YC Application Tool")
    print("=" * 40)
    print(f"Email: {YC_EMAIL} (fixed)")
    print("Workflow: Login → Search → Apply")
    print()
    
    confirm = input("Start simple application? (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        success = simple_yc_application()
        
        if success:
            print("\n🎉 Applications completed successfully!")
        else:
            print("\n❌ Application failed - check logs")
    else:
        print("❌ Cancelled")
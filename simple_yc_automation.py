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
Apply to the Kastle Founder Intern position using the successful YC navigation pattern.

PHASE 1: NAVIGATION & LOGIN
1. Go to https://www.workatastartup.com/jobs
2. Click "Log In" button (if not already logged in)
3. Enter credentials: {YC_EMAIL} / {YC_PASSWORD}
4. Submit login and wait for jobs dashboard

PHASE 2: JOB ACCESS
5. Navigate directly to: https://www.workatastartup.com/jobs/78885
6. Review Kastle Founder Intern job details
7. Click "Apply" to open application modal

PHASE 3: APPLICATION
8. Fill application with: "Hi! I'm Saksham, a CS student at Texas State University. I'm relentlessly resourceful with strong technical skills in Python and AI/ML. I learn fast and move faster - perfect for your autonomous, fast-paced environment. I've built automation systems and AI tools, and I'm excited to ship real products while working directly with founders at Kastle!"
9. Submit application

Use the proven navigation flow - be patient with modal text input.
    """
    
    print(f"🚀 Kastle Founder Intern Application")
    print(f"📧 Email: {YC_EMAIL}")
    print(f"🎯 Goal: Apply to Kastle Founder Intern position")
    print()
    
    try:
        # Create minimal task
        task = client.tasks.create_task(
            task=simple_prompt,
            llm="claude-sonnet-4-20250514",  # Use successful 14.ai model
            start_url="https://www.workatastartup.com/jobs",  # Start with jobs page (proven pattern)
            max_steps=20,  # Allow more steps for login + application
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
    print("🎯 Kastle Founder Intern Application Tool")
    print("=" * 40)
    print(f"Email: {YC_EMAIL} (fixed)")
    print("Target: Kastle Founder Intern (YC S24)")
    print("Workflow: Login → Apply Directly")
    print()
    
    confirm = input("Start Kastle application? (y/N): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        success = simple_yc_application()
        
        if success:
            print("\n🎉 Kastle application completed successfully!")
        else:
            print("\n❌ Application failed - check logs")
    else:
        print("❌ Cancelled")
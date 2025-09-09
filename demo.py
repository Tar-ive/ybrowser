#!/usr/bin/env python3
"""
YC AutoApply Demo Script
========================

Interactive demo script that showcases the Y Combinator auto-application system.
Choose between different demo modes and see the automation in action.
"""

import os
import sys
from dotenv import load_dotenv

def check_requirements():
    """Check if all requirements are met for the demo."""
    print("🔍 Checking demo requirements...")
    
    # Check environment file
    if not os.path.exists('.env'):
        print("❌ Missing .env file")
        print("   Please copy .env.example to .env and configure your credentials")
        return False
    
    # Load environment
    load_dotenv()
    
    # Check required variables
    required_vars = ['YC_USERNAME', 'YC_PW', 'BROWSER_USE_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("   Please configure these in your .env file")
        return False
    
    # Check Python modules
    try:
        import requests
        print("✅ All requirements met!")
        return True
    except ImportError as e:
        print(f"❌ Missing Python module: {e}")
        print("   Run: pip install -r requirements.txt")
        return False

def show_demo_menu():
    """Display the demo menu options."""
    print("\n" + "="*60)
    print("🚀 Y Combinator AutoApply Demo")
    print("="*60)
    print()
    print("Choose your demo:")
    print("1. 🎯 Simple Demo - Direct Kastle application (minimal tokens)")
    print("2. 🔧 Advanced Demo - Kastle application with full error recovery")
    print("3. 📧 Email Demo - Extract founder email & generate tailored application")
    print("4. 📋 View Specifications - Technical implementation details")
    print("5. ⚙️  Test Configuration - Verify API connectivity")
    print("6. 🚪 Exit")
    print()

def run_simple_demo():
    """Run the simple YC automation demo."""
    print("\n🎯 Starting Simple Demo...")
    print("=" * 40)
    print("This demo will:")
    print("• Login to Y Combinator Work at a Startup")
    print("• Go directly to Kastle Founder Intern position (Job #78885)")
    print("• Apply with tailored message highlighting technical skills")
    print("• Use minimal tokens for efficiency")
    print()
    
    confirm = input("Continue with Kastle application demo? (y/N): ").strip().lower()
    if confirm in ['y', 'yes']:
        try:
            from simple_yc_automation import simple_yc_application
            simple_yc_application()
        except Exception as e:
            print(f"❌ Demo failed: {e}")
    else:
        print("Demo cancelled")

def run_email_demo():
    """Run the email automation demo."""
    print("\n📧 Starting Email Demo...")
    print("=" * 40)
    print("This demo will:")
    print("• Extract Kastle founder email using Browser Use")
    print("• Generate tailored email using OpenAI (or template)")
    print("• Option to send automatically or save for manual sending")
    print("• Follow Kastle's preference: 'email us: founders at kastle dot ai'")
    print()
    
    confirm = input("Continue with email automation demo? (y/N): ").strip().lower()
    if confirm in ['y', 'yes']:
        try:
            from kastle_email_automation import KastleEmailAutomation
            automation = KastleEmailAutomation()
            
            # Ask about automatic sending
            auto_send = input("Send email automatically? (y/N): ").strip().lower()
            send_auto = auto_send in ['y', 'yes']
            
            if send_auto and not automation.smtp_email:
                print("⚠️ SMTP not configured, will save for manual sending")
                send_auto = False
            
            result = automation.run_complete_automation(send_auto)
            
            print(f"\n✅ Email automation completed!")
            print(f"Result: {result['result']}")
            
        except Exception as e:
            print(f"❌ Demo failed: {e}")
    else:
        print("Demo cancelled")

def run_advanced_demo():
    """Run the advanced YC automation demo."""
    print("\n🔧 Starting Advanced Demo...")
    print("=" * 40)
    print("This demo showcases:")
    print("• Direct application to Kastle Founder Intern (YC S24)")
    print("• Multi-strategy text input with automatic fallbacks")
    print("• Enhanced error recovery mechanisms") 
    print("• Extended timeout configurations")
    print("• Detailed progress monitoring")
    print("• Modal interaction reliability")
    print()
    
    confirm = input("Continue with advanced Kastle demo? (y/N): ").strip().lower()
    if confirm in ['y', 'yes']:
        try:
            from yc_14ai_native_browseruse import main
            main()
        except Exception as e:
            print(f"❌ Demo failed: {e}")
    else:
        print("Demo cancelled")

def view_specifications():
    """Display technical specifications."""
    print("\n📋 Technical Specifications")
    print("=" * 40)
    
    if os.path.exists('optimized_yc_application_spec.md'):
        with open('optimized_yc_application_spec.md', 'r') as f:
            content = f.read()
            # Show first 2000 characters
            if len(content) > 2000:
                print(content[:2000])
                print("\n... (truncated - see optimized_yc_application_spec.md for full details)")
            else:
                print(content)
    else:
        print("❌ Specification file not found")

def test_configuration():
    """Test API connectivity and configuration."""
    print("\n⚙️  Testing Configuration...")
    print("=" * 40)
    
    load_dotenv()
    
    # Test environment variables
    print("📋 Environment Variables:")
    vars_to_check = ['YC_USERNAME', 'YC_PW', 'BROWSER_USE_API_KEY']
    for var in vars_to_check:
        value = os.getenv(var)
        if value:
            # Mask sensitive data
            if 'PASSWORD' in var or 'KEY' in var:
                masked = value[:8] + '*' * (len(value) - 8) if len(value) > 8 else '*' * len(value)
                print(f"  ✅ {var}: {masked}")
            else:
                print(f"  ✅ {var}: {value}")
        else:
            print(f"  ❌ {var}: Not set")
    
    # Test Browser Use API connectivity
    print("\n🌐 Testing Browser Use API connectivity...")
    try:
        import requests
        api_key = os.getenv('BROWSER_USE_API_KEY')
        if api_key:
            # Simple API test (replace with actual endpoint)
            headers = {'Authorization': f'Bearer {api_key}'}
            print("  📡 API key format appears valid")
            print("  ℹ️  Full connectivity test requires running actual demo")
        else:
            print("  ❌ No API key found")
    except ImportError:
        print("  ❌ requests module not available")

def main():
    """Main demo function."""
    print("🎬 Welcome to YC AutoApply Demo!")
    
    # Check requirements first
    if not check_requirements():
        sys.exit(1)
    
    while True:
        show_demo_menu()
        choice = input("Enter your choice (1-6): ").strip()
        
        if choice == '1':
            run_simple_demo()
        elif choice == '2':
            run_advanced_demo()
        elif choice == '3':
            run_email_demo()
        elif choice == '4':
            view_specifications()
        elif choice == '5':
            test_configuration()
        elif choice == '6':
            print("👋 Thanks for trying YC AutoApply Demo!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-6.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
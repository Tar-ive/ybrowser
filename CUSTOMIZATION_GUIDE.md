# Customization Guide: Adapting for Other Companies

This guide shows you how to adapt the Y Combinator AutoApply system for any other company or position.

## 🎯 Quick Start for New Company

### Step 1: Update Target Company

**File: `simple_yc_workflow.json`** - Update job details:
```json
{
  "target_job": {
    "company": "YourTargetCompany",
    "position": "Your Target Position",
    "job_id": "NEW_JOB_ID",
    "url": "https://www.workatastartup.com/jobs/NEW_JOB_ID"
  }
}
```

**File: `kastle_email_automation.py`** - Update fallback company info (lines 88-95):
```python
extracted_info = {
    'founder_email': 'founders@yourcompany.ai',
    'company': 'YourCompany',
    'position': 'Your Position',
    'compensation': '$X - $Y/month',
    'requirements': [
        'Your company requirement 1',
        'Your company requirement 2',
        'Your company requirement 3'
    ]
}
```

### Step 2: Update Application Messages

**File: `simple_yc_automation.py`** - Line 52:
```python
"Application message: 'Hi [Company] team, I'm [Your Name], [your background]. [Customize based on company requirements and your skills]'"
```

**File: `yc_14ai_native_browseruse.py`** - Lines 127-135:
```python
"Hi [Company] team,

I'm [Your Name], [your background and relevant skills]. [Explain why you're perfect for their specific requirements].

[Mention company-specific technologies or values]. [Show enthusiasm for their mission].

Ready to contribute immediately and excited about [specific opportunity aspect].

Best,
[Your Name]"
```

**File: `kastle_email_automation.py`** - Update template email (lines 251-267):
```python
body = f"""Hi {kastle_info['company']} founders,

I'm {self.applicant_name}, [your background]. I'm genuinely excited about the [position] opportunity at {kastle_info['company']}.

[Customize based on company requirements]:
• [Requirement 1] - [How you meet it]
• [Requirement 2] - [Your relevant experience]
• [Requirement 3] - [Your skills/background]

[Company-specific paragraph about why you want to work there]

Ready to contribute from day one.

Best,
{self.applicant_name}
{self.applicant_email}"""
```

### Step 3: Update Your Credentials

**File: `.env`**:
```env
# Your Y Combinator account
YC_USERNAME=your_email@domain.com
YC_PW=your_yc_password

# Keep the same API keys (reusable)
BROWSER_USE_API_KEY=your_browser_use_key
ANTHROPIC_API_KEY=your_claude_key

# Optional: Your email for automatic sending
SMTP_EMAIL=your_sending_email@gmail.com
SMTP_APP_PASSWORD=your_app_password
```

## 🔄 Advanced Customization

### For Different Job Boards

If applying to jobs outside Y Combinator, update navigation URLs:

**Files to modify:**
- `simple_yc_automation.py:41-42` - Update login and job URLs
- `yc_14ai_native_browseruse.py:82-84` - Update navigation flow
- `kastle_email_automation.py:75-76` - Update Browser Use target URLs

### For Different Application Methods

**Email-Only Companies:**
- Focus on `kastle_email_automation.py`
- Update email extraction logic for their website structure
- Customize email templates for their communication style

**Form-Only Companies:**
- Use `simple_yc_automation.py` or `yc_14ai_native_browseruse.py`
- Update form field selectors and flow
- Modify application messages for their form requirements

### For Different Industries

**Startup vs Corporate:**
- Startup: Use casual, direct language
- Corporate: Use formal, structured language
- Update application message tone accordingly

## 📝 Message Customization Templates

### Tech Startup Template
```
Hi [Company] team,

I'm [Name], a [background] passionate about [company's tech focus]. I'm excited about [specific opportunity] at [Company].

Key alignments:
• [Technical skill] - [relevant project/experience]
• [Company value] - [how you embody it]
• [Specific requirement] - [your background]

I've built [relevant projects] and am ready to [specific contribution]. [Company's mission] resonates with my goals in [relevant field].

Ready to contribute immediately.

Best,
[Name]
```

### Corporate Position Template
```
Dear [Company] Hiring Team,

I am writing to express my strong interest in the [Position] role at [Company]. With my background in [relevant field], I am well-positioned to contribute to your team.

Relevant qualifications:
• [Requirement 1]: [Your experience/education]
• [Requirement 2]: [Your skills/projects]  
• [Requirement 3]: [Your achievements]

I am particularly drawn to [Company] because of [specific reason]. My experience in [relevant area] would enable me to [specific contribution].

I look forward to the opportunity to discuss my qualifications further.

Sincerely,
[Name]
```

## 🧪 Testing Your Customizations

### Before Running Live Automation:

1. **Test Configuration**:
   ```bash
   python demo.py
   # Choose option 5 to test configuration
   ```

2. **Dry Run Email Generation**:
   ```bash
   python kastle_email_automation.py
   # Choose "N" for automatic sending to review first
   ```

3. **Review Generated Content**:
   - Check `*_application_email.txt` file
   - Verify company name, position, and personal details
   - Ensure message tone matches company culture

### Common Customization Mistakes:

❌ **Don't forget to update:**
- Company name in all scripts
- Job URLs and IDs
- Application message content
- Your personal details

✅ **Always verify:**
- Email addresses are correct
- Job IDs match the actual posting
- Application messages are relevant
- API keys are valid

## 🚀 Ready-to-Use Examples

### Example 1: OpenAI Application
```python
# Update kastle_email_automation.py
'founder_email': 'careers@openai.com'
'company': 'OpenAI'
'position': 'Research Intern'

# Message template
"Hi OpenAI team,

I'm [Name], a [background] fascinated by AI safety and alignment. I'm excited about the Research Intern opportunity at OpenAI.

My work in [AI/ML area] aligns with OpenAI's mission of safe AGI. I've built [relevant projects] and understand the importance of [safety/alignment concept].

Ready to contribute to responsible AI development.

Best,
[Name]"
```

### Example 2: Stripe Application  
```python
# Update configuration
'founder_email': 'jobs@stripe.com'
'company': 'Stripe'  
'position': 'Software Engineering Intern'

# Message template
"Hi Stripe team,

I'm [Name], a [background] passionate about fintech and scalable systems. I'm excited about the SWE Intern opportunity at Stripe.

My experience with [relevant tech stack] and [payment systems/APIs] aligns with Stripe's technical challenges. I've built [relevant projects] and appreciate Stripe's focus on [developer experience/reliability].

Ready to help expand the GDP of the internet.

Best,
[Name]"
```

This guide provides everything you need to adapt the automation system for any company or position!
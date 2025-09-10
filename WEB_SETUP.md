# YBrowser Web Interface Setup

## Quick Start

1. **Install Dependencies**:
   ```bash
   cd yc-autoapply-demo
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   - Edit `.env` file with your credentials:
     ```
     YC_USERNAME=your_email@gmail.com
     YC_PW=your_password
     BROWSER_USE_API_KEY=your_browseruse_api_key
     ANTHROPIC_API_KEY=your_claude_api_key  # For email automation
     ```

3. **Start the Web Interface**:
   ```bash
   python app.py
   ```
   
4. **Access YBrowser**: Open http://localhost:5001 in your browser

## Features

- **YC-Themed Interface**: Orange color scheme matching Y Combinator branding
- **Three Automation Types**:
  - Email (recommended) - Extract founder email + AI-generated application
  - Simple Web Form - Direct job application with basic error handling
  - Advanced Web Form - Enhanced automation with multi-strategy recovery
- **Real-Time Progress Tracking**: Live updates and logs during automation
- **Secure Credential Input**: Protected password fields with toggle visibility, autocomplete prevention, and session-based security

## API Endpoints

- `POST /start_automation` - Start an automation job
- `GET /job_status/{job_id}` - Get real-time job progress
- `GET /job_result/{job_id}` - Get final job results
- `GET /health` - Health check endpoint

## Usage

1. Enter your YC credentials (email/password)
2. Enter your Browser Use API key
3. Paste the job URL (must start with `https://www.workatastartup.com/jobs/`)
4. Select automation type and click "Start Automation"
5. Monitor progress in real-time modal

## Job URL Format

Only Y Combinator job URLs are accepted:
- ✅ `https://www.workatastartup.com/jobs/78885`
- ❌ `https://jobs.ycombinator.com/...` (old format)
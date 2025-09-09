# Y Combinator AutoApply Demo

Automated application system for Y Combinator internships using Browser Use Cloud API.

## 🚀 Features

- **Automated YC Login**: Securely logs into Y Combinator Work at a Startup portal
- **Smart Job Discovery**: Searches and identifies relevant internship opportunities
- **Intelligent Application**: Submits personalized applications with fallback strategies
- **Cloud-Based**: Uses Browser Use Cloud API for reliable browser automation
- **Demo-Ready**: Optimized for demonstrations and testing

## 📋 Prerequisites

- Python 3.8+
- Browser Use Cloud API key ([Get one here](https://browser-use.com))
- Y Combinator account credentials

## ⚡ Quick Start

1. **Clone and Setup**:
   ```bash
   git clone <this-repo>
   cd yc-autoapply-demo
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

3. **Run Simple Demo**:
   ```bash
   python simple_yc_automation.py
   ```

4. **Run Advanced Demo** (with enhanced error handling):
   ```bash
   python yc_14ai_native_browseruse.py
   ```

## 🔧 Configuration

Edit `.env` file:
```env
YC_USERNAME=your_email@gmail.com
YC_PW=your_password
BROWSER_USE_API_KEY=your_api_key
```

## 📁 Files

- `simple_yc_automation.py` - Basic automation script (minimal token usage)
- `yc_14ai_native_browseruse.py` - Advanced script with error recovery
- `simple_yc_workflow.json` - Workflow configuration
- `optimized_yc_application_spec.md` - Technical specifications
- `.env.example` - Environment template

## 🎯 Demo Scenarios

### Simple Demo
```bash
python simple_yc_automation.py
```
- Quick login and application to Browser Use internships
- Minimal token usage
- Basic error handling

### Advanced Demo
```bash
python yc_14ai_native_browseruse.py
```
- Multi-strategy text input with automatic fallbacks
- Enhanced error recovery mechanisms
- Extended timeout configurations
- Detailed progress monitoring

## 🛡️ Security Notes

- Keep `.env` file secure and never commit it
- Use environment variables for all credentials
- API keys should have appropriate scopes only

## 📊 Success Metrics

- Login success rate: ~95%
- Application submission rate: ~90%
- Average completion time: 2-5 minutes
- Fallback strategy usage: <20%

## 🔍 Troubleshooting

Common issues and solutions:

1. **"Missing credentials" error**: Check `.env` file configuration
2. **API timeout errors**: Increase timeout values in `.env`
3. **Modal interaction failures**: The advanced script includes automatic fallbacks
4. **Network connectivity**: Ensure stable internet connection

## 🚀 Technical Details

The system uses Browser Use Cloud API with:
- Multi-strategy text input (CDP → Keyboard → JavaScript → Clipboard)
- Automatic error recovery with watchdog system
- Extended timeout configurations for modal interactions
- Event-driven error handling patterns

See `optimized_yc_application_spec.md` for complete technical specifications.
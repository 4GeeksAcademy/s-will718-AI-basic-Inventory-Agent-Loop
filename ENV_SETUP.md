# .env Configuration Guide

## Overview

The system now automatically loads your Groq API key from the `.env` file in the project root directory. No need to manually export the environment variable!

---

## Setup (.env file)

### Your .env File

Your `.env` file should contain:

```env
GROQ_API_KEY=gsk-your-actual-key-here
```

**Location**: Place this file in the project root directory, same level as `agent.py` and `api.py`.

---

## Getting Your API Key

1. Visit https://console.groq.com/keys
2. Click **"Create API Key"**
3. Copy the entire key (starts with `gsk-`)
4. Add it to your `.env` file

---

## Running the System

### Option 1: With .env File (Recommended)
```bash
python run.py
```

The system will automatically:
- Read your API key from `.env`
- Start the API server
- Start the agent
- Begin accepting commands

### Option 2: Manual Environment Variable (Still Works)
```bash
export GROQ_API_KEY='gsk-your-key'
python run.py
```

### Option 3: Direct Agent Run
```bash
python agent.py
```

---

## Security Notes

✅ **Safe**:
- `.env` files are local only
- Not committed to git (see `.gitignore`)
- Only readable by your user

⚠️ **Never**:
- Share your `.env` file
- Commit it to version control
- Paste your key in public places

---

## Troubleshooting

### ".env file not found"
Make sure the `.env` file is in the project root directory:
```
/workspaces/s-will718-AI-basic-Inventory-Agent-Loop/
├── .env                 ← File should be here
├── agent.py
├── api.py
└── ...
```

### "GROQ_API_KEY not set"
Check that your `.env` file contains:
```env
GROQ_API_KEY=gsk-...
```

(No quotes needed in .env file)

### "Invalid API key"
1. Verify you copied the entire key from https://console.groq.com/keys
2. Make sure there are no extra spaces or quotes
3. Try creating a new key

---

## Multiple Environments

If you need different keys for different environments:

```env
# Development
GROQ_API_KEY=gsk-dev-key-here

# Or for production (create separate .env.prod)
# GROQ_API_KEY=gsk-prod-key-here
```

Then load selectively:
```bash
python run.py  # Uses .env
# or
python agent.py  # Also loads .env
```

---

## Example .env

```env
# Groq API Configuration
GROQ_API_KEY=gsk-proj_1234567890abcdefghijklmnopqrstuvwxyzABCD

# Optional: Override defaults if needed
# LLM_MODEL=mixtral-8x7b-32768
# API_PORT=8000
```

---

## Environment Variable Priority

The system checks environment variables in this order:

1. `.env` file (if it exists)
2. Shell environment variables (export GROQ_API_KEY=...)
3. System environment variables

This means you can override `.env` by exporting a variable:
```bash
export GROQ_API_KEY='gsk-override-key'
python run.py  # Uses override key, not .env
```

---

## Next Steps

1. ✅ Create `.env` file with your GROQ_API_KEY
2. ✅ Run `python run.py`
3. ✅ Start managing inventory!

---

## Support

For issues with .env loading:
- Check file is in project root
- Verify syntax: `KEY=value` (no quotes)
- Try running with explicit export: `export GROQ_API_KEY='...' && python run.py`
- Check file permissions: `ls -la .env`

---

**You're all set!** Your API key is now safely stored in `.env` ✅

# Deploying Handy-Plus to Vercel

## Quick Deploy

1. **Install Vercel CLI**:
```bash
npm install -g vercel
```

2. **Login to Vercel**:
```bash
vercel login
```

3. **Deploy**:
```bash
cd /home/sven/Documents/VOICE/handy-plus
vercel
```

4. **Set Environment Variable**:
After deployment, add your Claude API key:
```bash
vercel env add ANTHROPIC_API_KEY production
```
Then paste your API key when prompted.

5. **Redeploy** (to apply the environment variable):
```bash
vercel --prod
```

## What Gets Deployed

The Vercel deployment includes:
- ✓ Claude API integration (quality processing)
- ✓ Smart routing logic
- ✓ CORS enabled for web access
- ✓ RESTful API endpoints

**Note**: Ollama (fast mode) is NOT available on Vercel since it requires a local server. The Vercel deployment uses Claude API only.

## API Endpoints

Your deployed API will be available at `https://your-project.vercel.app`:

### POST /process
Process text with Claude API:
```bash
curl -X POST https://your-project.vercel.app/process \
  -H "Content-Type: application/json" \
  -d '{"text": "um so yeah i think we should fix this bug"}'
```

### GET /health
Check API health:
```bash
curl https://your-project.vercel.app/health
```

### POST /route
Check routing decision:
```bash
curl -X POST https://your-project.vercel.app/route \
  -H "Content-Type: application/json" \
  -d '{"text": "sample text"}'
```

## Environment Variables

Required:
- `ANTHROPIC_API_KEY` - Your Claude API key

Set via Vercel dashboard or CLI:
```bash
vercel env add ANTHROPIC_API_KEY production
```

## Local vs Cloud

**Local (Full Version)**:
- Fast mode (Ollama) ~100-200ms
- Quality mode (Claude) ~500-1500ms
- Complete privacy with local processing

**Vercel (Cloud Version)**:
- Quality mode only (Claude API)
- Accessible from anywhere
- No local dependencies
- ~500-1500ms latency (network dependent)

## Usage Example

```javascript
// Browser/Web App
async function processVoice(text) {
  const response = await fetch('https://your-project.vercel.app/process', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text })
  });
  const result = await response.json();
  return result.processed;
}
```

## Hybrid Setup (Recommended)

1. **Local Development**: Run full version with Ollama for fast processing
2. **Production/Remote**: Use Vercel deployment for access from anywhere
3. **Mobile/Web Apps**: Point to Vercel deployment

This gives you the best of both worlds: fast local processing when available, and cloud access when remote.

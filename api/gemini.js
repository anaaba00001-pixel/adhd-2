export default async function handler(req, res) {
    if (req.method !== 'POST') {
        return res.status(405).json({ error: 'Method Not Allowed' });
    }
    const apiKey = process.env.GEMINI_API_KEY;
    if (!apiKey) {
        return res.status(500).json({ error: 'GEMINI_API_KEY is not configured on the server.' });
    }
    const now = Date.now();
    globalThis.__rafiqRate = globalThis.__rafiqRate || new Map();
    const identity = req.headers['x-forwarded-for']?.split(',')[0]?.trim() || 'anonymous';
    const entry = globalThis.__rafiqRate.get(identity) || { started: now, count: 0 };
    if (now - entry.started > 60000) { entry.started = now; entry.count = 0; }
    entry.count += 1;
    globalThis.__rafiqRate.set(identity, entry);
    if (entry.count > 20) return res.status(429).json({ error: 'Too many requests. Try again shortly.' });
    try {
        const { contents, systemInstruction, generationConfig } = req.body || {};
        if (!Array.isArray(contents) || contents.length === 0) {
            return res.status(400).json({ error: 'Invalid request body.' });
        }
        const payload = { contents };
        if (systemInstruction) payload.systemInstruction = systemInstruction;
        if (generationConfig) payload.generationConfig = generationConfig;

        const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=${encodeURIComponent(apiKey)}`;
        const upstream = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        const data = await upstream.json();
        if (!upstream.ok) {
            return res.status(upstream.status).json({ error: data?.error?.message || 'Gemini API error' });
        }
        const text = data?.candidates?.[0]?.content?.parts?.[0]?.text || '';
        return res.status(200).json({ text, candidates: data.candidates });
    } catch (err) {
        return res.status(500).json({ error: 'Internal proxy error' });
    }
}

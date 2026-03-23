document.getElementById('shortenBtn').addEventListener('click', async () => {
    const url = document.getElementById('urlInput').value;
    if (!url) return alert('Please enter a URL');

    const res = await fetch('/shorten', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
    });
    const data = await res.json();

    if (data.short_url) {
        document.getElementById('result').classList.remove('hidden');
        document.getElementById('shortLink').href = data.short_url;
        document.getElementById('shortLink').textContent = data.short_url;
    } else {
        alert('Error shortening URL');
    }
});

document.getElementById('copyBtn').addEventListener('click', () => {
    const link = document.getElementById('shortLink').href;
    navigator.clipboard.writeText(link);
    alert('Copied to clipboard!');
});

document.getElementById('checkStatsBtn').addEventListener('click', async () => {
    const code = document.getElementById('codeInput').value;
    if (!code) return alert('Enter a short code');

    const res = await fetch(`/api/stats/${code}`);
    if (res.ok) {
        const data = await res.json();
        document.getElementById('statsResult').classList.remove('hidden');
        document.getElementById('clickCount').textContent = data.clicks;
        document.getElementById('createdAt').textContent = new Date(data.created_at).toLocaleString();
    } else {
        alert('Code not found');
    }
});

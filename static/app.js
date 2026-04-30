import React, { useEffect, useMemo, useState } from 'https://esm.sh/react@18.3.1';
import { createRoot } from 'https://esm.sh/react-dom@18.3.1/client';

const defaults = {
  language: 'english',
  theme: 'generic',
  word_count: 4,
  separator: '-',
  use_separator: true,
  capitalization: 'none',
  include_numbers: false,
  include_specials: false,
  include_emoji: false,
};

function meterClass(entropy) {
  if (entropy >= 60) return 'very-strong';
  if (entropy >= 50) return 'strong';
  if (entropy >= 40) return 'good';
  if (entropy >= 30) return 'fair';
  return 'weak';
}

function App() {
  const [opts, setOpts] = useState({
    languages: ['english'],
    themes: ['generic', 'nature', 'technology'],
    separators: ['-', ' ', '_'],
    capitalization: ['none', 'first', 'all', 'random'],
  });
  const [settings, setSettings] = useState(defaults);
  const [generated, setGenerated] = useState('');
  const [analysis, setAnalysis] = useState({ entropy_bits: 0, length: 0, compliance: { nist_like: false, owasp_like: false } });
  const [message, setMessage] = useState('Generate a passphrase to begin.');
  const [darkMode, setDarkMode] = useState(true);
  const [autoClearSeconds, setAutoClearSeconds] = useState(20);

  useEffect(() => {
    document.body.dataset.theme = darkMode ? 'dark' : 'light';
  }, [darkMode]);

  useEffect(() => {
    fetch('/api/options').then((r) => r.json()).then((data) => setOpts(data)).catch(() => setMessage('Could not load options.'));
  }, []);

  useEffect(() => {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/service-worker.js').catch(() => null);
    }
  }, []);

  const strengthText = useMemo(() => {
    const e = analysis.entropy_bits;
    if (e >= 60) return 'Very strong';
    if (e >= 50) return 'Strong';
    if (e >= 40) return 'Good';
    if (e >= 30) return 'Fair';
    return 'Weak';
  }, [analysis]);

  async function generate() {
    const res = await fetch('/api/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(settings),
    });
    const data = await res.json();
    if (!res.ok) {
      setMessage(data.error || 'Generation failed.');
      return;
    }
    setGenerated(data.passphrase);
    setAnalysis({ entropy_bits: data.entropy_bits, length: data.length, compliance: data.compliance });
    setMessage(data.why_secure.join(' '));
  }

  async function analyzeInput(value) {
    setGenerated(value);
    if (!value) return;
    const res = await fetch('/api/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ passphrase: value }),
    });
    const data = await res.json();
    if (res.ok) {
      setAnalysis(data);
    }
  }

  async function copyPassphrase() {
    if (!generated) return;
    await navigator.clipboard.writeText(generated);
    setMessage(`Copied to clipboard. It will auto-clear in ${autoClearSeconds}s.`);
    setTimeout(() => {
      navigator.clipboard.writeText(' ').catch(() => null);
      setMessage('Clipboard cleared to reduce exposure risk.');
    }, autoClearSeconds * 1000);
  }

  function downloadForManager() {
    if (!generated) return;
    const payload = JSON.stringify(
      {
        type: 'passphrase-export',
        created_at: new Date().toISOString(),
        passphrase: generated,
        entropy_bits: analysis.entropy_bits,
      },
      null,
      2,
    );
    const blob = new Blob([payload], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'passphrase-export.json';
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    React.createElement('main', { className: 'container' },
      React.createElement('header', null,
        React.createElement('h1', null, 'User-Friendly Passphrase Generator'),
        React.createElement('p', null, 'Secure, memorable, and private-by-design passphrases in under 30 seconds.'),
      ),
      React.createElement('section', { className: 'panel' },
        React.createElement('div', { className: 'grid' },
          React.createElement('label', null, 'Language',
            React.createElement('select', {
              value: settings.language,
              onChange: (e) => setSettings({ ...settings, language: e.target.value }),
            }, opts.languages.map((l) => React.createElement('option', { key: l, value: l }, l))),
          ),
          React.createElement('label', null, 'Theme',
            React.createElement('select', {
              value: settings.theme,
              onChange: (e) => setSettings({ ...settings, theme: e.target.value }),
            }, opts.themes.map((t) => React.createElement('option', { key: t, value: t }, t))),
          ),
          React.createElement('label', null, 'Words (3-5)',
            React.createElement('input', {
              type: 'number', min: 3, max: 5, value: settings.word_count,
              onChange: (e) => setSettings({ ...settings, word_count: Number(e.target.value) }),
            }),
          ),
          React.createElement('label', null, 'Separator',
            React.createElement('select', {
              value: settings.separator,
              onChange: (e) => setSettings({ ...settings, separator: e.target.value }),
            }, opts.separators.map((s) => React.createElement('option', { key: s, value: s }, s === ' ' ? '[space]' : s))),
          ),
          React.createElement('label', { className: 'inline' },
            React.createElement('input', {
              type: 'checkbox', checked: settings.use_separator,
              onChange: (e) => setSettings({ ...settings, use_separator: e.target.checked }),
            }),
            'Use separator',
          ),
          React.createElement('label', null, 'Capitalization',
            React.createElement('select', {
              value: settings.capitalization,
              onChange: (e) => setSettings({ ...settings, capitalization: e.target.value }),
            }, opts.capitalization.map((c) => React.createElement('option', { key: c, value: c }, c))),
          ),
        ),
        React.createElement('div', { className: 'toggles' },
          ['include_numbers', 'include_specials', 'include_emoji'].map((key) =>
            React.createElement('label', { key, className: 'inline' },
              React.createElement('input', {
                type: 'checkbox',
                checked: settings[key],
                onChange: (e) => setSettings({ ...settings, [key]: e.target.checked }),
              }),
              key.replaceAll('_', ' '),
            ),
          ),
        ),
        React.createElement('div', { className: 'cta-row' },
          React.createElement('button', { onClick: generate }, 'Generate passphrase'),
          React.createElement('button', { onClick: copyPassphrase, className: 'secondary' }, 'Copy'),
          React.createElement('button', { onClick: downloadForManager, className: 'secondary' }, 'Export JSON'),
          React.createElement('button', { onClick: () => setDarkMode(!darkMode), className: 'secondary' }, darkMode ? 'Light mode' : 'Dark mode'),
        ),
        React.createElement('label', null, 'Or paste/edit your own passphrase for live analysis',
          React.createElement('textarea', {
            value: generated,
            onChange: (e) => analyzeInput(e.target.value),
            rows: 2,
            placeholder: 'Passphrase appears here…',
          }),
        ),
        React.createElement('label', null, 'Clipboard auto-clear (seconds)',
          React.createElement('input', {
            type: 'number', min: 5, max: 120, value: autoClearSeconds,
            onChange: (e) => setAutoClearSeconds(Number(e.target.value)),
          }),
        ),
      ),
      React.createElement('section', { className: 'panel' },
        React.createElement('h2', null, 'Strength Analysis'),
        React.createElement('div', { className: `meter ${meterClass(analysis.entropy_bits)}` },
          React.createElement('div', { className: 'fill' }),
        ),
        React.createElement('p', null, `${strengthText} • ${analysis.entropy_bits} bits • ${analysis.length} chars`),
        React.createElement('ul', null,
          React.createElement('li', null, `NIST-style indicator: ${analysis.compliance.nist_like ? 'Pass' : 'Improve length/entropy'}`),
          React.createElement('li', null, `OWASP-style indicator: ${analysis.compliance.owasp_like ? 'Pass' : 'Add length/randomness'}`),
        ),
        React.createElement('p', { className: 'small' }, message),
      ),
      React.createElement('section', { className: 'panel small' },
        React.createElement('h2', null, 'Why passphrases?'),
        React.createElement('p', null, 'Long multi-word passphrases are easier to remember and can offer stronger resistance to guessing when generated randomly. This app uses cryptographic randomness and does not store or transmit generated passphrases beyond your active request.'),
      ),
    )
  );
}

createRoot(document.getElementById('root')).render(React.createElement(App));

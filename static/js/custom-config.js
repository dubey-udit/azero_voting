/* ============================================================================
 * AZERO VoteChain – Declarative UI/UX & Copy Customization Configuration
 * ============================================================================
 * Edit these defaults to permanently customize branding, design tokens, layout,
 * and UI text, OR use the live "Customize UI & Text" studio in the app header
 * and export an updated custom-config.js file.
 */

window.VOTECHAIN_DESIGN_PRESETS = {
  'obsidian-emerald': {
    id: 'obsidian-emerald',
    name: 'Obsidian Emerald',
    tagline: 'Default cryptographic dark palette',
    theme: 'dark',
    primaryAccent: '#00e5a3',
    secondaryAccent: '#38bdf8',
    fontPairing: 'space-inter',
    radiusScale: 20,
    glassBlur: 18,
    density: 'comfortable',
    layout: 'sidebar-left',
    ambientEffects: true,
  },
  'civic-azure': {
    id: 'civic-azure',
    name: 'Civic Azure',
    tagline: 'Institutional gov-tech blue',
    theme: 'dark',
    primaryAccent: '#3b82f6',
    secondaryAccent: '#22d3ee',
    fontPairing: 'jakarta-inter',
    radiusScale: 14,
    glassBlur: 14,
    density: 'comfortable',
    layout: 'sidebar-left',
    ambientEffects: true,
  },
  'sovereign-violet': {
    id: 'sovereign-violet',
    name: 'Sovereign ZKP',
    tagline: 'Zero-knowledge violet & teal',
    theme: 'dark',
    primaryAccent: '#a78bfa',
    secondaryAccent: '#2dd4bf',
    fontPairing: 'space-inter',
    radiusScale: 18,
    glassBlur: 20,
    density: 'comfortable',
    layout: 'sidebar-left',
    ambientEffects: true,
  },
  'bharat-civic': {
    id: 'bharat-civic',
    name: 'Saffron & Emerald',
    tagline: 'Hackathon showcase palette',
    theme: 'dark',
    primaryAccent: '#ff9933',
    secondaryAccent: '#10b981',
    fontPairing: 'jakarta-inter',
    radiusScale: 16,
    glassBlur: 16,
    density: 'comfortable',
    layout: 'sidebar-left',
    ambientEffects: true,
  },
  'daylight-paper': {
    id: 'daylight-paper',
    name: 'Daylight Crisp',
    tagline: 'High-contrast clean light theme',
    theme: 'light',
    primaryAccent: '#059669',
    secondaryAccent: '#0284c7',
    fontPairing: 'editorial-serif',
    radiusScale: 12,
    glassBlur: 8,
    density: 'comfortable',
    layout: 'top-tabs',
    ambientEffects: false,
  },
};

window.VOTECHAIN_FONT_PAIRINGS = {
  'space-inter': {
    label: 'Space Grotesk + Inter (Default)',
    display: "'Space Grotesk', 'Inter', system-ui, -apple-system, sans-serif",
    sans: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
  },
  'jakarta-inter': {
    label: 'Plus Jakarta Sans (Modern SaaS)',
    display: "'Plus Jakarta Sans', 'Inter', system-ui, sans-serif",
    sans: "'Plus Jakarta Sans', 'Inter', system-ui, sans-serif",
  },
  'editorial-serif': {
    label: 'Editorial Georgia + Sans (Civic)',
    display: "Georgia, 'Times New Roman', serif",
    sans: "'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif",
  },
  'mono-cyber': {
    label: 'JetBrains Mono + Space (Technical)',
    display: "'JetBrains Mono', monospace",
    sans: "'Space Grotesk', 'Inter', system-ui, sans-serif",
  },
};

window.VOTECHAIN_CUSTOM_DEFAULTS = {
  design: {
    preset: 'obsidian-emerald',
    theme: 'dark',
    primaryAccent: '#00e5a3',
    secondaryAccent: '#38bdf8',
    fontPairing: 'space-inter',
    radiusScale: 20,
    glassBlur: 18,
    density: 'comfortable',
    layout: 'sidebar-left',
    ambientEffects: true,
  },
  brand: {
    pageTitle: 'AZERO VoteChain – Integrity Demo 2026',
    electionTitleOverride: '',
  },
  visibility: {
    showScopePill: true,
    showSidebarCards: true,
    showNavBadges: true,
  },
  textOverrides: {
    en: {},
    hi: {},
    bn: {},
    te: {},
  },
};

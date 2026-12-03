/* ============================================================================
 * AZERO VoteChain – Live UI/UX Design & Copy Customizer Engine
 * ============================================================================
 * Manages live theme presets, colors, fonts, spacing, navigation layout,
 * visibility chrome, inline click-to-edit copy inspection, and JSON / JS export.
 */

(() => {
  'use strict';

  const STORAGE_KEY = 'azero_votechain_customizer_v1';

  const hooks = {
    getLang: () => 'en',
    onThemeSync: () => {},
    onRefreshText: () => {},
    onToast: () => {},
  };

  let initialized = false;
  let copyPickerActive = false;
  let activeEditLang = 'en';
  let activeCategory = 'ALL';
  let searchQuery = '';

  function cloneDefaults() {
    const src = window.VOTECHAIN_CUSTOM_DEFAULTS || {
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
      brand: { pageTitle: 'AZERO VoteChain – Integrity Demo 2026', electionTitleOverride: '' },
      visibility: { showScopePill: true, showSidebarCards: true, showNavBadges: true },
      textOverrides: { en: {}, hi: {}, bn: {}, te: {} },
    };
    return JSON.parse(JSON.stringify(src));
  }

  function normalizeHex(raw, fallback) {
    if (typeof raw !== 'string') return fallback;
    const trimmed = raw.trim();
    const withHash = trimmed.startsWith('#') ? trimmed : `#${trimmed}`;
    if (/^#[0-9a-fA-F]{6}$/.test(withHash)) return withHash.toLowerCase();
    if (/^#[0-9a-fA-F]{3}$/.test(withHash)) {
      const r = withHash[1];
      const g = withHash[2];
      const b = withHash[3];
      return `#${r}${r}${g}${g}${b}${b}`.toLowerCase();
    }
    return fallback;
  }

  function hexToRgb(hex) {
    const clean = normalizeHex(hex, '#00e5a3').slice(1);
    return {
      r: parseInt(clean.slice(0, 2), 16),
      g: parseInt(clean.slice(2, 4), 16),
      b: parseInt(clean.slice(4, 6), 16),
    };
  }

  function hexToRgba(hex, alpha) {
    const { r, g, b } = hexToRgb(hex);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function accessibleTextOnAccent(hex) {
    const { r, g, b } = hexToRgb(hex);
    const luminance = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
    return luminance > 0.56 ? '#031518' : '#ffffff';
  }

  function mergeConfig(raw) {
    const base = cloneDefaults();
    if (!raw || typeof raw !== 'object') return base;
    if (raw.design && typeof raw.design === 'object') {
      Object.assign(base.design, raw.design);
    }
    if (raw.brand && typeof raw.brand === 'object') {
      Object.assign(base.brand, raw.brand);
    }
    if (raw.visibility && typeof raw.visibility === 'object') {
      Object.assign(base.visibility, raw.visibility);
    }
    if (raw.textOverrides && typeof raw.textOverrides === 'object') {
      ['en', 'hi', 'bn', 'te'].forEach((lang) => {
        if (raw.textOverrides[lang] && typeof raw.textOverrides[lang] === 'object') {
          base.textOverrides[lang] = { ...base.textOverrides[lang], ...raw.textOverrides[lang] };
        }
      });
    }
    base.design.primaryAccent = normalizeHex(base.design.primaryAccent, '#00e5a3');
    base.design.secondaryAccent = normalizeHex(base.design.secondaryAccent, '#38bdf8');
    return base;
  }

  function loadStoredConfig() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return cloneDefaults();
      return mergeConfig(JSON.parse(raw));
    } catch {
      return cloneDefaults();
    }
  }

  let config = loadStoredConfig();

  function saveConfig() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
    } catch {
      // Ignore storage quota errors in private browsing
    }
    updateOverrideCountBadge();
  }

  function applyDesignToDom() {
    const root = document.documentElement;
    const d = config.design;
    const v = config.visibility;
    const isLight = d.theme === 'light';

    root.setAttribute('data-theme', isLight ? 'light' : 'dark');
    root.setAttribute('data-layout', d.layout || 'sidebar-left');
    root.setAttribute('data-density', d.density || 'comfortable');

    root.classList.toggle('no-ambient', !d.ambientEffects);
    root.classList.toggle('hide-scope-pill', !v.showScopePill);
    root.classList.toggle('hide-sidebar-cards', !v.showSidebarCards);
    root.classList.toggle('hide-nav-badges', !v.showNavBadges);

    const primary = normalizeHex(d.primaryAccent, isLight ? '#059669' : '#00e5a3');
    const secondary = normalizeHex(d.secondaryAccent, isLight ? '#0284c7' : '#38bdf8');
    root.style.setProperty('--accent-emerald', primary);
    root.style.setProperty('--accent-emerald-dim', hexToRgba(primary, isLight ? 0.12 : 0.14));
    root.style.setProperty('--accent-emerald-border', hexToRgba(primary, isLight ? 0.34 : 0.36));
    root.style.setProperty('--accent-emerald-glow', hexToRgba(primary, isLight ? 0.42 : 0.65));
    root.style.setProperty('--btn-primary-text', accessibleTextOnAccent(primary));

    root.style.setProperty('--accent-cyan', secondary);
    root.style.setProperty('--accent-cyan-dim', hexToRgba(secondary, isLight ? 0.12 : 0.14));
    root.style.setProperty('--accent-cyan-border', hexToRgba(secondary, 0.32));

    const radiusLg = Math.max(0, Math.min(28, Number(d.radiusScale) || 0));
    const radiusMd = Math.max(0, Math.round(radiusLg * 0.7));
    const radiusSm = Math.max(0, Math.round(radiusLg * 0.4));
    root.style.setProperty('--radius-lg', `${radiusLg}px`);
    root.style.setProperty('--radius-md', `${radiusMd}px`);
    root.style.setProperty('--radius-sm', `${radiusSm}px`);

    const blurPx = Math.max(0, Math.min(28, Number(d.glassBlur) || 0));
    root.style.setProperty('--glass-blur', `${blurPx}px`);

    const pairings = window.VOTECHAIN_FONT_PAIRINGS || {};
    const pairing = pairings[d.fontPairing] || Object.values(pairings)[0];
    if (pairing) {
      root.style.setProperty('--font-display', pairing.display);
      root.style.setProperty('--font-sans', pairing.sans);
    }

    if (config.brand?.pageTitle?.trim()) {
      document.title = config.brand.pageTitle.trim();
    }

    hooks.onThemeSync(isLight ? 'light' : 'dark');
    updateOverrideCountBadge();
  }

  function countActiveOverrides() {
    const defaults = cloneDefaults();
    let count = 0;

    Object.keys(defaults.design).forEach((k) => {
      if (config.design[k] !== defaults.design[k]) count += 1;
    });
    Object.keys(defaults.visibility).forEach((k) => {
      if (config.visibility[k] !== defaults.visibility[k]) count += 1;
    });
    if ((config.brand.pageTitle || '').trim() !== defaults.brand.pageTitle) count += 1;
    if ((config.brand.electionTitleOverride || '').trim()) count += 1;

    ['en', 'hi', 'bn', 'te'].forEach((lang) => {
      const overrides = config.textOverrides[lang] || {};
      Object.values(overrides).forEach((val) => {
        if (typeof val === 'string' && val.trim().length > 0) count += 1;
      });
    });
    return count;
  }

  function updateOverrideCountBadge() {
    const badge = document.getElementById('customizerOverrideCount');
    if (!badge) return;
    const count = countActiveOverrides();
    badge.textContent = String(count);
    badge.classList.toggle('hidden', count === 0);
  }

  function renderPresetCards() {
    const grid = document.getElementById('customizerPresetGrid');
    const activeBadge = document.getElementById('custActivePresetBadge');
    const presets = window.VOTECHAIN_DESIGN_PRESETS || {};
    if (!grid) return;

    grid.innerHTML = '';
    Object.values(presets).forEach((preset) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `preset-card ${config.design.preset === preset.id ? 'active' : ''}`;
      btn.innerHTML = `
        <span class="preset-swatches">
          <span class="preset-dot" style="background:${preset.primaryAccent}"></span>
          <span class="preset-dot" style="background:${preset.secondaryAccent}"></span>
        </span>
        <strong>${preset.name}</strong>
        <small>${preset.tagline}</small>
      `;
      btn.addEventListener('click', () => {
        config.design = { ...config.design, ...preset, preset: preset.id };
        applyDesignToDom();
        saveConfig();
        syncControlsFromConfig();
        hooks.onRefreshText();
      });
      grid.appendChild(btn);
    });

    if (activeBadge) {
      activeBadge.textContent = config.design.preset || 'custom';
    }
  }

  function populateFontSelect() {
    const sel = document.getElementById('custFontPairing');
    const pairings = window.VOTECHAIN_FONT_PAIRINGS || {};
    if (!sel || sel.options.length > 0) return;

    Object.entries(pairings).forEach(([id, meta]) => {
      const opt = document.createElement('option');
      opt.value = id;
      opt.textContent = meta.label;
      sel.appendChild(opt);
    });
  }

  function syncControlsFromConfig() {
    const d = config.design;
    const v = config.visibility;

    renderPresetCards();

    document.querySelectorAll('#custThemeSeg .seg-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.themeOpt === d.theme);
    });
    document.querySelectorAll('#custDensitySeg .seg-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.densityOpt === d.density);
    });
    document.querySelectorAll('#custLayoutSeg .seg-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.layoutOpt === d.layout);
    });

    const pCol = document.getElementById('custPrimaryColor');
    const pHex = document.getElementById('custPrimaryHex');
    const sCol = document.getElementById('custSecondaryColor');
    const sHex = document.getElementById('custSecondaryHex');
    if (pCol) pCol.value = d.primaryAccent;
    if (pHex) pHex.value = d.primaryAccent;
    if (sCol) sCol.value = d.secondaryAccent;
    if (sHex) sHex.value = d.secondaryAccent;

    const fontSel = document.getElementById('custFontPairing');
    if (fontSel) fontSel.value = d.fontPairing;

    const rRange = document.getElementById('custRadiusRange');
    const rVal = document.getElementById('custRadiusValue');
    if (rRange) rRange.value = String(d.radiusScale);
    if (rVal) rVal.textContent = `${d.radiusScale}px`;

    const bRange = document.getElementById('custBlurRange');
    const bVal = document.getElementById('custBlurValue');
    if (bRange) bRange.value = String(d.glassBlur);
    if (bVal) bVal.textContent = `${d.glassBlur}px`;

    const amb = document.getElementById('custToggleAmbient');
    const scp = document.getElementById('custToggleScopePill');
    const sbc = document.getElementById('custToggleSidebarCards');
    const nbg = document.getElementById('custToggleNavBadges');
    if (amb) amb.checked = Boolean(d.ambientEffects);
    if (scp) scp.checked = Boolean(v.showScopePill);
    if (sbc) sbc.checked = Boolean(v.showSidebarCards);
    if (nbg) nbg.checked = Boolean(v.showNavBadges);

    const pageTitleInp = document.getElementById('custPageTitleInput');
    const electionTitleInp = document.getElementById('custElectionTitleInput');
    if (pageTitleInp) pageTitleInp.value = config.brand.pageTitle || '';
    if (electionTitleInp) electionTitleInp.value = config.brand.electionTitleOverride || '';

    const langSel = document.getElementById('custTextLangSelect');
    if (langSel) langSel.value = activeEditLang;
  }

  function getDictionaryKeysForLang(lang) {
    const i18n = window.VOTECHAIN_I18N || {};
    const enDict = i18n.en || {};
    const langDict = i18n[lang] || enDict;
    return Object.keys(enDict).map((key) => ({
      key,
      defaultText: langDict[key] || enDict[key] || key,
    }));
  }

  function renderTextKeyEditor(focusKey = null) {
    const listEl = document.getElementById('custTextKeyList');
    const countEl = document.getElementById('custKeyMatchCount');
    if (!listEl) return;

    const overrides = config.textOverrides[activeEditLang] || {};
    const q = searchQuery.trim().toLowerCase();
    const allEntries = getDictionaryKeysForLang(activeEditLang);

    const filtered = allEntries.filter(({ key, defaultText }) => {
      if (activeCategory !== 'ALL' && !key.startsWith(activeCategory)) return false;
      if (!q) return true;
      const customVal = (overrides[key] || '').toLowerCase();
      return (
        key.toLowerCase().includes(q) ||
        defaultText.toLowerCase().includes(q) ||
        customVal.includes(q)
      );
    });

    if (countEl) {
      countEl.textContent = `${filtered.length} ${filtered.length === 1 ? 'key' : 'keys'}`;
    }

    listEl.innerHTML = '';
    if (filtered.length === 0) {
      listEl.innerHTML = '<p class="muted" style="font-size:0.78rem">No matching text keys in this filter.</p>';
      return;
    }

    let elementToFocus = null;
    filtered.forEach(({ key, defaultText }) => {
      const currentOverride = overrides[key] || '';
      const isModified = currentOverride.trim().length > 0;
      const card = document.createElement('div');
      card.className = `cust-key-card ${isModified ? 'modified' : ''} ${focusKey === key ? 'flash-focus' : ''}`;

      const meta = document.createElement('div');
      meta.className = 'cust-key-meta';

      const codeEl = document.createElement('code');
      codeEl.textContent = key;
      meta.appendChild(codeEl);

      if (isModified) {
        const resetBtn = document.createElement('button');
        resetBtn.type = 'button';
        resetBtn.className = 'btn btn-ghost btn-xs';
        resetBtn.textContent = 'Reset';
        resetBtn.addEventListener('click', () => {
          delete config.textOverrides[activeEditLang][key];
          saveConfig();
          hooks.onRefreshText();
          renderTextKeyEditor(key);
        });
        meta.appendChild(resetBtn);
      }

      const isLong = defaultText.length > 62 || currentOverride.length > 62;
      const inputEl = document.createElement(isLong ? 'textarea' : 'input');
      if (!isLong) inputEl.type = 'text';
      inputEl.className = isLong ? 'cust-textarea' : 'cust-input';
      inputEl.placeholder = defaultText;
      inputEl.value = currentOverride;
      inputEl.setAttribute('aria-label', `Custom text for ${key}`);

      inputEl.addEventListener('input', (e) => {
        const val = e.target.value;
        if (!config.textOverrides[activeEditLang]) {
          config.textOverrides[activeEditLang] = {};
        }
        if (val.trim().length > 0) {
          config.textOverrides[activeEditLang][key] = val;
        } else {
          delete config.textOverrides[activeEditLang][key];
        }
        card.classList.toggle('modified', val.trim().length > 0);
        saveConfig();
        hooks.onRefreshText();
      });

      const defHint = document.createElement('div');
      defHint.className = 'cust-key-default';
      defHint.textContent = `Default: ${defaultText}`;

      card.appendChild(meta);
      card.appendChild(inputEl);
      card.appendChild(defHint);
      listEl.appendChild(card);

      if (focusKey === key) {
        elementToFocus = { card, inputEl };
      }
    });

    if (elementToFocus) {
      requestAnimationFrame(() => {
        elementToFocus.card.scrollIntoView({ block: 'center', behavior: 'smooth' });
        elementToFocus.inputEl.focus();
      });
    }
  }

  function switchStudioTab(tabName) {
    document.querySelectorAll('#customizerTabs .customizer-tab-btn').forEach((btn) => {
      const active = btn.dataset.tab === tabName;
      btn.classList.toggle('active', active);
      btn.setAttribute('aria-selected', String(active));
    });
    document.getElementById('custTabDesign')?.classList.toggle('hidden', tabName !== 'design');
    document.getElementById('custTabText')?.classList.toggle('hidden', tabName !== 'text');
    document.getElementById('custTabExport')?.classList.toggle('hidden', tabName !== 'export');
  }

  function openDrawer(tab = 'design') {
    disableCopyPicker();
    activeEditLang = hooks.getLang() || activeEditLang;
    syncControlsFromConfig();
    renderTextKeyEditor();
    switchStudioTab(tab);
    document.getElementById('customizerBackdrop')?.classList.remove('hidden');
    document.getElementById('customizerDrawer')?.classList.remove('hidden');
  }

  function closeDrawer() {
    document.getElementById('customizerBackdrop')?.classList.add('hidden');
    document.getElementById('customizerDrawer')?.classList.add('hidden');
  }

  function enableCopyPicker() {
    closeDrawer();
    copyPickerActive = true;
    document.documentElement.classList.add('copy-picker-active');
    document.getElementById('copyPickerBanner')?.classList.remove('hidden');
  }

  function disableCopyPicker() {
    copyPickerActive = false;
    document.documentElement.classList.remove('copy-picker-active');
    document.getElementById('copyPickerBanner')?.classList.add('hidden');
  }

  function handleCopyPickerClick(event) {
    if (!copyPickerActive) return;
    if (
      event.target.closest('#copyPickerBanner') ||
      event.target.closest('#customizerDrawer')
    ) {
      return;
    }

    event.preventDefault();
    event.stopPropagation();

    const matched = event.target.closest('[data-i18n], #sidebarElectionTitle');
    if (!matched) {
      disableCopyPicker();
      openDrawer('text');
      return;
    }

    disableCopyPicker();
    activeEditLang = hooks.getLang() || 'en';
    activeCategory = 'ALL';
    searchQuery = '';

    const catSel = document.getElementById('custTextCategorySelect');
    const srchInp = document.getElementById('custTextSearchInput');
    if (catSel) catSel.value = 'ALL';
    if (srchInp) srchInp.value = '';

    openDrawer('text');

    if (matched.id === 'sidebarElectionTitle') {
      const inp = document.getElementById('custElectionTitleInput');
      if (inp) inp.focus();
      hooks.onToast('Editing Sidebar Election Title.');
      return;
    }

    const key = matched.getAttribute('data-i18n');
    if (key) {
      renderTextKeyEditor(key);
      hooks.onToast(`Editing text key: ${key}`);
    }
  }

  function triggerDownload(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  }

  function buildPermanentConfigJsSource() {
    const serialized = JSON.stringify(config, null, 2);
    return `/* Generated by AZERO VoteChain UI/UX & Text Studio */
window.VOTECHAIN_DESIGN_PRESETS = window.VOTECHAIN_DESIGN_PRESETS || {};
window.VOTECHAIN_FONT_PAIRINGS = window.VOTECHAIN_FONT_PAIRINGS || {};
window.VOTECHAIN_CUSTOM_DEFAULTS = ${serialized};
`;
  }

  function markCustomPreset() {
    config.design.preset = 'custom';
    const badge = document.getElementById('custActivePresetBadge');
    if (badge) badge.textContent = 'custom';
    document.querySelectorAll('#customizerPresetGrid .preset-card').forEach((el) => {
      el.classList.remove('active');
    });
  }

  function bindDrawerEvents() {
    document.getElementById('openCustomizerBtn')?.addEventListener('click', () => openDrawer('design'));
    document.getElementById('closeCustomizerBtn')?.addEventListener('click', closeDrawer);
    document.getElementById('customizerBackdrop')?.addEventListener('click', closeDrawer);

    document.querySelectorAll('#customizerTabs .customizer-tab-btn').forEach((btn) => {
      btn.addEventListener('click', () => switchStudioTab(btn.dataset.tab));
    });

    document.querySelectorAll('#custThemeSeg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        config.design.theme = btn.dataset.themeOpt;
        markCustomPreset();
        applyDesignToDom();
        saveConfig();
        syncControlsFromConfig();
      });
    });

    const pCol = document.getElementById('custPrimaryColor');
    const pHex = document.getElementById('custPrimaryHex');
    const sCol = document.getElementById('custSecondaryColor');
    const sHex = document.getElementById('custSecondaryHex');

    pCol?.addEventListener('input', (e) => {
      config.design.primaryAccent = normalizeHex(e.target.value, '#00e5a3');
      if (pHex) pHex.value = config.design.primaryAccent;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    pHex?.addEventListener('input', (e) => {
      const hex = normalizeHex(e.target.value, '');
      if (!hex) return;
      config.design.primaryAccent = hex;
      if (pCol) pCol.value = hex;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    sCol?.addEventListener('input', (e) => {
      config.design.secondaryAccent = normalizeHex(e.target.value, '#38bdf8');
      if (sHex) sHex.value = config.design.secondaryAccent;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    sHex?.addEventListener('input', (e) => {
      const hex = normalizeHex(e.target.value, '');
      if (!hex) return;
      config.design.secondaryAccent = hex;
      if (sCol) sCol.value = hex;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custFontPairing')?.addEventListener('change', (e) => {
      config.design.fontPairing = e.target.value;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custRadiusRange')?.addEventListener('input', (e) => {
      config.design.radiusScale = Number(e.target.value);
      const label = document.getElementById('custRadiusValue');
      if (label) label.textContent = `${config.design.radiusScale}px`;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custBlurRange')?.addEventListener('input', (e) => {
      config.design.glassBlur = Number(e.target.value);
      const label = document.getElementById('custBlurValue');
      if (label) label.textContent = `${config.design.glassBlur}px`;
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
    });

    document.querySelectorAll('#custDensitySeg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        config.design.density = btn.dataset.densityOpt;
        markCustomPreset();
        applyDesignToDom();
        saveConfig();
        syncControlsFromConfig();
      });
    });

    document.querySelectorAll('#custLayoutSeg .seg-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        config.design.layout = btn.dataset.layoutOpt;
        markCustomPreset();
        applyDesignToDom();
        saveConfig();
        syncControlsFromConfig();
      });
    });

    document.getElementById('custToggleAmbient')?.addEventListener('change', (e) => {
      config.design.ambientEffects = e.target.checked;
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custToggleScopePill')?.addEventListener('change', (e) => {
      config.visibility.showScopePill = e.target.checked;
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custToggleSidebarCards')?.addEventListener('change', (e) => {
      config.visibility.showSidebarCards = e.target.checked;
      applyDesignToDom();
      saveConfig();
    });

    document.getElementById('custToggleNavBadges')?.addEventListener('change', (e) => {
      config.visibility.showNavBadges = e.target.checked;
      applyDesignToDom();
      saveConfig();
    });

    // Tab 2: Copy & Text Studio
    document.getElementById('startCopyPickerBtn')?.addEventListener('click', enableCopyPicker);
    document.getElementById('cancelCopyPickerBtn')?.addEventListener('click', disableCopyPicker);
    document.addEventListener('click', handleCopyPickerClick, true);
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (copyPickerActive) disableCopyPicker();
        else closeDrawer();
      }
    });

    document.getElementById('custPageTitleInput')?.addEventListener('input', (e) => {
      config.brand.pageTitle = e.target.value;
      document.title = e.target.value.trim() || 'AZERO VoteChain – Integrity Demo 2026';
      saveConfig();
    });

    document.getElementById('custElectionTitleInput')?.addEventListener('input', (e) => {
      config.brand.electionTitleOverride = e.target.value;
      saveConfig();
      hooks.onRefreshText();
    });

    document.getElementById('custTextLangSelect')?.addEventListener('change', (e) => {
      activeEditLang = e.target.value;
      renderTextKeyEditor();
    });

    document.getElementById('custTextCategorySelect')?.addEventListener('change', (e) => {
      activeCategory = e.target.value;
      renderTextKeyEditor();
    });

    document.getElementById('custTextSearchInput')?.addEventListener('input', (e) => {
      searchQuery = e.target.value;
      renderTextKeyEditor();
    });

    // Tab 3: Export / Import / Reset
    document.getElementById('exportConfigJsonBtn')?.addEventListener('click', () => {
      triggerDownload(
        'votechain-custom-ui.json',
        JSON.stringify(config, null, 2),
        'application/json'
      );
      hooks.onToast('Exported UI/UX & text settings as votechain-custom-ui.json.');
    });

    document.getElementById('downloadCustomConfigJsBtn')?.addEventListener('click', () => {
      triggerDownload(
        'custom-config.js',
        buildPermanentConfigJsSource(),
        'application/javascript'
      );
      hooks.onToast('Downloaded custom-config.js for permanent deployment.');
    });

    const fileInput = document.getElementById('importConfigFileInput');
    document.getElementById('importConfigJsonBtn')?.addEventListener('click', () => {
      fileInput?.click();
    });

    fileInput?.addEventListener('change', async (e) => {
      const file = e.target.files?.[0];
      if (!file) return;
      try {
        const text = await file.text();
        config = mergeConfig(JSON.parse(text));
        applyDesignToDom();
        saveConfig();
        syncControlsFromConfig();
        renderTextKeyEditor();
        hooks.onRefreshText();
        hooks.onToast('Imported UI/UX & text configuration successfully.');
      } catch {
        hooks.onToast('Invalid configuration JSON file.', true);
      } finally {
        e.target.value = '';
      }
    });

    const resetDesign = () => {
      const def = cloneDefaults();
      config.design = def.design;
      config.visibility = def.visibility;
      applyDesignToDom();
      saveConfig();
      syncControlsFromConfig();
      hooks.onRefreshText();
      hooks.onToast('UI/UX design reset to defaults.');
    };

    const resetText = () => {
      const def = cloneDefaults();
      config.brand = def.brand;
      config.textOverrides = def.textOverrides;
      document.title = config.brand.pageTitle;
      saveConfig();
      syncControlsFromConfig();
      renderTextKeyEditor();
      hooks.onRefreshText();
      hooks.onToast('Custom text overrides cleared.');
    };

    const resetAll = () => {
      config = cloneDefaults();
      applyDesignToDom();
      saveConfig();
      syncControlsFromConfig();
      renderTextKeyEditor();
      hooks.onRefreshText();
      hooks.onToast('All UI/UX & text customizations restored to defaults.');
    };

    document.getElementById('resetDesignOnlyBtn')?.addEventListener('click', resetDesign);
    document.getElementById('resetTextOnlyBtn')?.addEventListener('click', resetText);
    document.getElementById('resetAllCustomBtn')?.addEventListener('click', resetAll);
    document.getElementById('quickResetCustomBtn')?.addEventListener('click', resetAll);
  }

  // Apply stored CSS theme tokens immediately to avoid flash before DOMContentLoaded
  applyDesignToDom();

  window.VoteChainCustomizer = {
    init(options = {}) {
      if (options.getLang) hooks.getLang = options.getLang;
      if (options.onThemeSync) hooks.onThemeSync = options.onThemeSync;
      if (options.onRefreshText) hooks.onRefreshText = options.onRefreshText;
      if (options.onToast) hooks.onToast = options.onToast;
      if (!initialized) {
        populateFontSelect();
        bindDrawerEvents();
        initialized = true;
      }
      activeEditLang = hooks.getLang() || 'en';
      applyDesignToDom();
      syncControlsFromConfig();
      renderTextKeyEditor();
    },

    resolveText(key, lang) {
      const langMap = config.textOverrides?.[lang];
      const val = langMap && langMap[key];
      if (typeof val === 'string' && val.trim().length > 0) {
        return val;
      }
      return null;
    },

    getElectionTitleOverride() {
      const val = config.brand?.electionTitleOverride;
      return typeof val === 'string' && val.trim().length > 0 ? val.trim() : null;
    },

    setTheme(theme) {
      config.design.theme = theme === 'light' ? 'light' : 'dark';
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
      syncControlsFromConfig();
    },

    getTheme() {
      return config.design.theme === 'light' ? 'light' : 'dark';
    },

    setReadableMode() {
      config.design.density = 'spacious';
      markCustomPreset();
      applyDesignToDom();
      saveConfig();
      syncControlsFromConfig();
    },

    syncLanguage(lang) {
      if (!lang) return;
      activeEditLang = lang;
      if (initialized) {
        const langSel = document.getElementById('custTextLangSelect');
        if (langSel) langSel.value = lang;
        renderTextKeyEditor();
      }
    },
  };
})();

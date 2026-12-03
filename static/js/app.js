/* ============================================================================
   AZERO VoteChain – Vote for One
   Interactive Frontend Controller across all 4 modules
   ============================================================================ */

(() => {
  'use strict';

  const SECTORS = {
    admin: {
      sessionKey: 'azero_votechain_admin_session',
      label: 'Election Admin Sector',
      dirKey: 'admins',
      navLockId: 'navAdminLockBadge',
      gateId: 'adminAuthGate',
      bodyId: 'adminConsoleBody',
      officerLabelId: 'adminOfficerLabel',
      presetChipsId: 'adminPresetChips',
      mobileFormId: 'adminMobileForm',
      mobileInputId: 'adminMobileInput',
      requestBtnId: 'requestAdminOtpBtn',
      otpPanelId: 'adminOtpPanel',
      otpTargetId: 'adminOtpTargetText',
      otpOfficerMetaId: 'adminOtpOfficerMeta',
      otpCountdownId: 'adminOtpCountdown',
      demoSmsBoxId: 'adminDemoSmsBox',
      demoSmsCodeId: 'adminDemoSmsCode',
      fillBtnId: 'fillDemoOtpBtn',
      otpFormId: 'adminOtpForm',
      otpDigitsId: 'adminOtpDigits',
      changeBtnId: 'changeAdminMobileBtn',
      resendBtnId: 'resendAdminOtpBtn',
      feedbackId: 'adminLoginFeedback',
      logoutBtnId: 'adminLogoutBtn',
      unregSample: '+919999900000',
    },
    auditor: {
      sessionKey: 'azero_votechain_auditor_session',
      label: 'Auditor Explorer Sector',
      dirKey: 'auditors',
      navLockId: 'navAuditorLockBadge',
      gateId: 'auditorAuthGate',
      bodyId: 'auditorConsoleBody',
      officerLabelId: 'auditorOfficerLabel',
      presetChipsId: 'auditorPresetChips',
      mobileFormId: 'auditorMobileForm',
      mobileInputId: 'auditorMobileInput',
      requestBtnId: 'requestAuditorOtpBtn',
      otpPanelId: 'auditorOtpPanel',
      otpTargetId: 'auditorOtpTargetText',
      otpOfficerMetaId: 'auditorOtpOfficerMeta',
      otpCountdownId: 'auditorOtpCountdown',
      demoSmsBoxId: 'auditorDemoSmsBox',
      demoSmsCodeId: 'auditorDemoSmsCode',
      fillBtnId: 'fillAuditorDemoOtpBtn',
      otpFormId: 'auditorOtpForm',
      otpDigitsId: 'auditorOtpDigits',
      changeBtnId: 'changeAuditorMobileBtn',
      resendBtnId: 'resendAuditorOtpBtn',
      feedbackId: 'auditorLoginFeedback',
      logoutBtnId: 'auditorLogoutBtn',
      unregSample: '+919999900000',
    },
  };

  function loadStoredSectorSession(sector) {
    try {
      const raw = sessionStorage.getItem(SECTORS[sector].sessionKey);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  }

  function saveStoredSectorSession(sector, sessionObj) {
    state.sectorSessions[sector] = sessionObj;
    try {
      if (sessionObj) {
        sessionStorage.setItem(SECTORS[sector].sessionKey, JSON.stringify(sessionObj));
      } else {
        sessionStorage.removeItem(SECTORS[sector].sessionKey);
      }
    } catch {
      // Ignore storage quota errors in restricted modes
    }
  }

  function emptyAuthFlow() {
    return {
      challengeId: null,
      mobileNumber: '',
      maskedMobile: '',
      demoOtp: '',
      expiresAtMs: 0,
      timerId: null,
    };
  }

  const state = {
    lang: 'en',
    theme: 'dark',
    activeModule: 'voter',
    overview: null,
    voters: [],
    duplicates: [],
    sectorDirectories: {
      admin: [],
      auditor: [],
    },
    sectorSessions: {
      admin: loadStoredSectorSession('admin'),
      auditor: loadStoredSectorSession('auditor'),
    },
    sectorAuthFlows: {
      admin: emptyAuthFlow(),
      auditor: emptyAuthFlow(),
    },
    pendingExplorerCommitment: null,
    explorer: null,
    seatResults: null,
    gpsTelemetry: null,
    selectedGpsSeatCode: null,
    gpsDashboardCollapsed: false,
    selectedSeatFilter: 'ALL',
    contract: null,
    auditFilter: 'ALL',
    highlightedCommitment: null,
    activeArchStage: 0,
    voterFlow: {
      step: 1,
      ocrVerified: false,
      livenessVerified: false,
      livenessBlinkCount: 0,
      livenessRequiredBlinks: 2,
      livenessTimers: [],
      blinkMonitorTimer: null,
      selfieCaptured: false,
      gpsVerified: false,
      geoCoords: null,
      verifiedVoter: null,
      credential: null,
      selectedChoiceId: null,
      blindingSalt: generateHexSalt(16),
      receipt: null,
      cameraStream: null,
    },
  };

  const ARCH_STAGES = [
    {
      title: '01. Voter Eligibility Verification & MongoDB Registry',
      summary:
        'Guides voters through document matching, simulated OCR extraction, camera liveness detection, and GPS geofence checks validated against stored records in MongoDB.',
      inputs: 'UniqueID Number, Full Name, DOB, OCR Fields, Simulated Liveness & GPS Lock',
      outputs: 'Verified voter flag (verified: true) in MongoDB voters collection',
      scope: 'Demo Simulation (OCR/Liveness/GPS simulated; MongoDB check real)',
    },
    {
      title: '02. Anonymous Credential Generation & Privacy Firewall',
      summary:
        'Issues one unlinkable anonymous voting credential token and derives a one-time nullifier hash. The MongoDB voter document only records credential_issued: true—never the token or nullifier.',
      inputs: 'Verified voter_id + server domain salt',
      outputs: 'Unlinkable credential_token + nullifier_hash + CREDENTIAL_ISSUED audit block',
      scope: 'Real SHA-256 & Structural Separation (ZK membership proof planned for production)',
    },
    {
      title: '03. Masked Ballot Casting & Commitment Creation',
      summary:
        'Voter selects a candidate or NOTA. Client and server compute a salted masked ballot digest and SHA-256 ballot commitment paired strictly with the nullifier hash—stripping all PII.',
      inputs: 'nullifier_hash + choice_id + random blinding_salt',
      outputs: 'masked_ballot_hash + commitment_hash + Verifiable Voting Receipt',
      scope: 'Real Commitment Hashing & Double-Vote Nullifier Blocking',
    },
    {
      title: '04. Append-Only Hash Trail & Server-Side Integrity Audit',
      summary:
        'Chains every genesis, credential, ballot commitment, duplicate rejection, and election state transition via SHA-256. Server audit verifies chain continuity and confirms total commitments match tallied votes.',
      inputs: 'Full audit_chain + ballots collection + candidate tally',
      outputs: '4-point Cryptographic Integrity Scorecard & Privacy-Preserving Tally',
      scope: 'Local Server Audit Trail (Demonstrates verifiable math without identity exposure)',
    },
    {
      title: '05. Aleph Zero ink! Smart Contract Target (Stub)',
      summary:
        'Illustrates the planned on-chain Rust/ink! contract architecture where spent nullifiers, ballot commitments, and rolling audit roots are settled transparently on Aleph Zero.',
      inputs: 'nullifier_hash, commitment_hash, candidate_index, ZK proof bytes',
      outputs: 'Immutable on-chain BallotCommitted events & public contract verification',
      scope: 'Implementation Stub Only (contracts/azero_votechain/lib.rs — Not Deployed)',
    },
  ];

  function generateHexSalt(byteCount) {
    const arr = new Uint8Array(byteCount);
    if (window.crypto && window.crypto.getRandomValues) {
      window.crypto.getRandomValues(arr);
    } else {
      for (let i = 0; i < byteCount; i += 1) arr[i] = Math.floor(Math.random() * 256);
    }
    return Array.from(arr, (b) => b.toString(16).padStart(2, '0')).join('');
  }

  async function sha256Hex(text) {
    if (window.crypto && window.crypto.subtle) {
      const encoded = new TextEncoder().encode(text);
      const buf = await window.crypto.subtle.digest('SHA-256', encoded);
      return Array.from(new Uint8Array(buf), (b) => b.toString(16).padStart(2, '0')).join('');
    }
    return 'sha256_preview_' + btoa(unescape(encodeURIComponent(text))).slice(0, 32);
  }

  function t(key) {
    const custom = window.VoteChainCustomizer?.resolveText(key, state.lang);
    if (typeof custom === 'string' && custom.length > 0) {
      return custom;
    }
    const dict = window.VOTECHAIN_I18N[state.lang] || window.VOTECHAIN_I18N.en;
    return dict[key] || window.VOTECHAIN_I18N.en[key] || key;
  }

  function applyTranslations() {
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (key) el.textContent = t(key);
    });
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.lang === state.lang);
    });
    window.VoteChainCustomizer?.syncLanguage(state.lang);
    window.VoteChainHelpDesk?.syncLanguage(state.lang);
    renderAllDynamicSections();
  }

  function showToast(message, isError = false) {
    const banner = document.getElementById('toastBanner');
    banner.textContent = message;
    banner.classList.toggle('error', isError);
    banner.classList.remove('hidden');
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => banner.classList.add('hidden'), 4200);
  }

  function inferSectorForPath(path) {
    if (path.startsWith('/api/auditor/') || path.startsWith('/api/explorer')) {
      return 'auditor';
    }
    if (
      path.startsWith('/api/admin/') ||
      path === '/api/voters/register' ||
      path === '/api/telemetry/gps'
    ) {
      return 'admin';
    }
    return null;
  }

  async function api(path, options = {}) {
    const headers = { 'Content-Type': 'application/json' };
    const sector = options.sector || inferSectorForPath(path);
    if (sector && state.sectorSessions[sector]?.session_token) {
      headers.Authorization = `Bearer ${state.sectorSessions[sector].session_token}`;
    }
    const opts = {
      method: options.method || 'GET',
      headers,
    };
    if (options.body !== undefined) {
      opts.body = JSON.stringify(options.body);
    }
    const resp = await fetch(path, opts);
    const data = await resp.json();
    if (!resp.ok) {
      if (resp.status === 401 && data.auth_required) {
        const failedSector = data.sector || sector;
        if (failedSector && SECTORS[failedSector]) {
          saveStoredSectorSession(failedSector, null);
          renderAdminModule();
          renderExplorerModule();
        }
      }
      const err = new Error(data.error || `Request failed (${resp.status})`);
      err.status = resp.status;
      err.data = data;
      throw err;
    }
    return data;
  }

  async function refreshAllData() {
    const [overview, votersResp, seatResults, adminDir, auditorDir] = await Promise.all([
      api('/api/overview'),
      api('/api/voters'),
      api('/api/results/seats'),
      api('/api/admin/auth/directory'),
      api('/api/auditor/auth/directory'),
    ]);
    state.overview = overview;
    state.voters = votersResp.voters || [];
    state.seatResults = seatResults;
    state.sectorDirectories.admin = adminDir.admins || [];
    state.sectorDirectories.auditor = auditorDir.auditors || [];

    if (state.sectorSessions.admin?.session_token) {
      try {
        const [dupResp, gpsTelemetry] = await Promise.all([
          api('/api/admin/duplicates'),
          api('/api/telemetry/gps'),
        ]);
        state.duplicates = dupResp.duplicates || [];
        state.gpsTelemetry = gpsTelemetry;
      } catch (err) {
        if (err.status === 401) {
          saveStoredSectorSession('admin', null);
          state.duplicates = [];
          state.gpsTelemetry = null;
        } else {
          throw err;
        }
      }
    } else {
      state.duplicates = [];
      state.gpsTelemetry = null;
    }

    if (state.sectorSessions.auditor?.session_token) {
      try {
        state.explorer = await api('/api/explorer');
      } catch (err) {
        if (err.status === 401) {
          saveStoredSectorSession('auditor', null);
          state.explorer = null;
        } else {
          throw err;
        }
      }
    } else {
      state.explorer = null;
    }

    if (!state.contract) {
      state.contract = await api('/api/architecture/contract');
    }
    renderAllDynamicSections();
  }

  function renderAllDynamicSections() {
    renderHeaderAndSidebar();
    renderVoterPresets();
    renderVirtualIdPreview();
    renderVoterElectionLock();
    renderBallotCandidates();
    renderAdminModule();
    renderExplorerModule();
    renderArchitectureModule();
    renderSeatResultsModule();
  }

  function renderHeaderAndSidebar() {
    if (!state.overview) return;
    const { election, metrics, storage_mode } = state.overview;

    const pill = document.getElementById('headerElectionStatePill');
    const pillLabel = document.getElementById('headerElectionStateLabel');
    pill.className = `election-status-pill ${election.state}`;
    pillLabel.textContent = election.state.toUpperCase();

    const customElectionTitle = window.VoteChainCustomizer?.getElectionTitleOverride();
    document.getElementById('sidebarElectionTitle').textContent =
      customElectionTitle || election.title;
    document.getElementById('sidebarBallotsCount').textContent = metrics.committed_ballots;
    document.getElementById('sidebarBlockedCount').textContent = metrics.rejected_duplicates;
    document.getElementById('sidebarBlocksCount').textContent = metrics.audit_blocks;
    document.getElementById('storageModeBadge').textContent = storage_mode;
    window.VoteChainHelpDesk?.refreshPreflight();
  }

  /* ============================================================================
     MODULE SWITCHING
     ============================================================================ */
  function switchModule(moduleName) {
    state.activeModule = moduleName;
    document.querySelectorAll('.nav-item').forEach((item) => {
      item.classList.toggle('active', item.dataset.module === moduleName);
    });
    document.querySelectorAll('.module-panel').forEach((panel) => {
      panel.classList.toggle('active', panel.id === `module-${moduleName}`);
    });
  }

  /* ============================================================================
     MODULE 1: VOTER DASHBOARD
     ============================================================================ */
  function renderAdminGpsDashboard() {
    const body = document.getElementById('adminGpsDashboardBody');
    const toggleBtn = document.getElementById('toggleGpsDashboardBtn');
    if (body && toggleBtn) {
      body.classList.toggle('hidden', state.gpsDashboardCollapsed);
      toggleBtn.textContent = state.gpsDashboardCollapsed
        ? t('gpsDash.toggleShow')
        : t('gpsDash.toggleHide');
    }
    if (!state.gpsTelemetry || state.gpsDashboardCollapsed) return;

    const tel = state.gpsTelemetry;
    const dyn =
      (window.VOTECHAIN_DYNAMIC_I18N && window.VOTECHAIN_DYNAMIC_I18N[state.lang]) ||
      window.VOTECHAIN_DYNAMIC_I18N.en;
    const topV = tel.highest_voting_region;
    const topF = tel.most_fraud_area;

    document.getElementById('gpsTopRegionName').textContent = topV
      ? `${topV.seat_name} (${topV.seat_code})`
      : '—';
    document.getElementById('gpsTopRegionMeta').textContent = topV
      ? `${topV.votes_cast} ${topV.votes_cast === 1 ? dyn.voteSingular : dyn.votePlural} (${topV.turnout_percent}%) • ${topV.gps.lat.toFixed(2)}°N, ${topV.gps.lng.toFixed(2)}°E`
      : '—';

    document.getElementById('gpsTopFraudName').textContent = topF
      ? `${topF.seat_name} (${topF.seat_code})`
      : '—';
    document.getElementById('gpsTopFraudMeta').textContent = topF
      ? `${topF.duplicate_fraud_attempts} blocked (${topF.fraud_share_percent}% of blocks) • ${topF.gps.lat.toFixed(2)}°N, ${topF.gps.lng.toFixed(2)}°E`
      : '—';

    document.getElementById('gpsOverallTurnout').textContent = `${tel.overall_turnout_percent}%`;
    document.getElementById('gpsOverallTurnoutMeta').textContent =
      `${tel.total_votes_cast}/${tel.total_eligible_voters} ballots • ${tel.areas.length} GPS zones • ${tel.total_fraud_attempts} fraud blocked`;

    // Render SVG GPS Coordinate Map (Lat 10..31 N, Lng 70..91 E)
    const svg = document.getElementById('gpsGeoRadarSvg');
    if (svg) {
      const w = 420;
      const h = 240;
      const padX = 42;
      const padY = 30;
      const minLat = 9;
      const maxLat = 32;
      const minLng = 65;
      const maxLng = 92;

      const project = (lat, lng) => {
        const clampedLat = Math.max(minLat, Math.min(maxLat, lat));
        const clampedLng = Math.max(minLng, Math.min(maxLng, lng));
        const x = padX + ((clampedLng - minLng) / (maxLng - minLng)) * (w - padX * 2);
        const y = h - padY - ((clampedLat - minLat) / (maxLat - minLat)) * (h - padY * 2);
        return { x, y };
      };

      const selectedCode =
        state.selectedGpsSeatCode || (topV ? topV.seat_code : tel.areas[0]?.seat_code);

      let gridLines = '';
      for (let gx = 0; gx <= 4; gx += 1) {
        const xPos = padX + (gx / 4) * (w - padX * 2);
        const lngVal = Math.round(minLng + (gx / 4) * (maxLng - minLng));
        gridLines += `<line x1="${xPos}" y1="${padY}" x2="${xPos}" y2="${h - padY}" stroke="rgba(148,163,184,0.14)" stroke-dasharray="3 3"/>`;
        gridLines += `<text x="${xPos}" y="${h - 6}" text-anchor="middle" fill="#64748b" font-size="9" font-family="monospace">${lngVal}°E</text>`;
      }
      for (let gy = 0; gy <= 3; gy += 1) {
        const yPos = padY + (gy / 3) * (h - padY * 2);
        const latVal = Math.round(maxLat - (gy / 3) * (maxLat - minLat));
        gridLines += `<line x1="${padX}" y1="${yPos}" x2="${w - padX}" y2="${yPos}" stroke="rgba(148,163,184,0.14)" stroke-dasharray="3 3"/>`;
        gridLines += `<text x="6" y="${yPos + 3}" fill="#64748b" font-size="9" font-family="monospace">${latVal}°N</text>`;
      }

      const maxVotes = Math.max(...tel.areas.map((a) => a.votes_cast), 1);
      const pinsSvg = tel.areas
        .map((area) => {
          const { x, y } = project(area.gps.lat, area.gps.lng);
          const voteRadius = 8 + (area.votes_cast / maxVotes) * 11;
          const isSelected = area.seat_code === selectedCode;
          const fraudHalo =
            area.duplicate_fraud_attempts > 0
              ? `<circle cx="${x}" cy="${y}" r="${voteRadius + 6}" fill="rgba(251,113,133,0.16)" stroke="#FB7185" stroke-width="1.4" stroke-dasharray="3 2"/>`
              : '';
          const selectRing = isSelected
            ? `<circle cx="${x}" cy="${y}" r="${voteRadius + 10}" fill="none" stroke="var(--accent-cyan)" stroke-width="1.5"/>`
            : '';

          let labelX = x;
          let labelY = y - voteRadius - 13;
          let anchor = 'middle';
          if (area.seat_code === 'KA-BLR-01') {
            labelX = x + voteRadius + 13;
            labelY = y + 4;
            anchor = 'start';
          } else if (area.seat_code === 'TS-HYD-02') {
            labelX = x + voteRadius + 13;
            labelY = y - 2;
            anchor = 'start';
          } else if (area.seat_code === 'MH-PUN-03') {
            labelX = x - voteRadius - 13;
            labelY = y + 3;
            anchor = 'end';
          }

          return `
            <g class="gps-pin-btn" data-seat-code="${escapeHtml(area.seat_code)}">
              ${selectRing}
              ${fraudHalo}
              <circle cx="${x}" cy="${y}" r="${voteRadius}" fill="var(--accent-emerald-dim)" stroke="var(--accent-emerald)" stroke-width="1.8"/>
              <circle cx="${x}" cy="${y}" r="3.5" fill="var(--accent-emerald)"/>
              <text x="${labelX}" y="${labelY}" text-anchor="${anchor}" fill="currentColor" font-size="10" font-weight="600">${escapeHtml(area.seat_code)} (${area.turnout_percent}%)</text>
            </g>
          `;
        })
        .join('');

      svg.innerHTML = `
        ${gridLines}
        ${pinsSvg}
      `;

      svg.querySelectorAll('.gps-pin-btn').forEach((pin) => {
        pin.addEventListener('click', () => {
          state.selectedGpsSeatCode = pin.getAttribute('data-seat-code');
          renderAdminGpsDashboard();
        });
      });

      const inspected =
        tel.areas.find((a) => a.seat_code === selectedCode) || tel.areas[0];
      const readoutEl = document.getElementById('gpsPinReadout');
      if (inspected && readoutEl) {
        readoutEl.textContent =
          `${inspected.seat_name} (${inspected.seat_code}) • GPS ${inspected.gps.lat.toFixed(4)}°N, ${inspected.gps.lng.toFixed(4)}°E • ${inspected.votes_cast}/${inspected.eligible_voters} votes (${inspected.turnout_percent}% turnout, ${inspected.share_of_total_votes_percent}% share) • ${inspected.duplicate_fraud_attempts} duplicate/fraud blocked`;
      }
    }

    // Render Seat Vote % & Fraud Hotspot Progress List
    const barsContainer = document.getElementById('gpsAreaBarsList');
    if (barsContainer) {
      barsContainer.innerHTML = '';
      const selectedCode =
        state.selectedGpsSeatCode || (topV ? topV.seat_code : tel.areas[0]?.seat_code);

      tel.areas.forEach((area) => {
        const row = document.createElement('div');
        row.className = `gps-area-row ${area.seat_code === selectedCode ? 'selected-area' : ''}`;
        const fraudBadgeClass = area.duplicate_fraud_attempts > 0 ? 'badge-rose' : 'badge-emerald';
        const topVoteTag = area.is_highest_voting
          ? '<span class="badge badge-emerald">TOP VOTING</span>'
          : '';
        const topFraudTag = area.is_highest_fraud
          ? '<span class="badge badge-rose">TOP FRAUD</span>'
          : '';

        row.innerHTML = `
          <div class="gps-area-top">
            <span><strong>${escapeHtml(area.seat_name)}</strong> <span class="muted">(${escapeHtml(area.seat_code)})</span></span>
            <div class="gps-area-badges">
              ${topVoteTag}
              ${topFraudTag}
              <span class="badge ${fraudBadgeClass}">${area.duplicate_fraud_attempts} blocked</span>
            </div>
          </div>
          <div class="tally-track">
            <div class="tally-fill" style="width:${area.turnout_percent}%; background: ${area.is_highest_voting ? 'var(--accent-emerald)' : 'var(--accent-cyan)'};"></div>
          </div>
          <div class="gps-area-sub">
            <span>GPS ${area.gps.lat.toFixed(2)}°N, ${area.gps.lng.toFixed(2)}°E</span>
            <span>${area.votes_cast}/${area.eligible_voters} (${area.turnout_percent}% turnout • ${area.share_of_total_votes_percent}% share)</span>
          </div>
        `;
        row.addEventListener('click', () => {
          state.selectedGpsSeatCode = area.seat_code;
          renderAdminGpsDashboard();
        });
        barsContainer.appendChild(row);
      });
    }
  }

  function setVoterStep(stepNum) {
    state.voterFlow.step = stepNum;
    document.querySelectorAll('#voterStepper .step').forEach((el) => {
      const s = Number(el.dataset.step);
      el.classList.toggle('active', s === stepNum);
      el.classList.toggle('done', s < stepNum);
    });
    for (let i = 1; i <= 4; i += 1) {
      const panel = document.getElementById(`voter-step-${i}`);
      panel.classList.toggle('hidden', i !== stepNum);
      panel.classList.toggle('active', i === stepNum);
    }
    window.VoteChainHelpDesk?.refreshPreflight();
  }

  function renderVoterPresets() {
    const container = document.getElementById('voterPresetChips');
    if (!container) return;
    const currentId = document.getElementById('inputVoterId').value.trim().toUpperCase();
    container.innerHTML = '';

    const showcaseVoters = state.voters.filter((v) => v.showcase_preset !== false);
    const listToRender = showcaseVoters.length ? showcaseVoters : state.voters.slice(0, 6);

    listToRender.forEach((voter) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'preset-chip';
      if (voter.voter_id.toUpperCase() === currentId) btn.classList.add('selected');
      if (voter.credential_issued) btn.classList.add('already-voted');

      const tag = voter.credential_issued ? ' • Credential Issued' : ' • Eligible';
      btn.innerHTML = `<strong>${escapeHtml(voter.full_name)}</strong> <span>(${escapeHtml(voter.constituency_code)}${tag})</span>`;
      btn.addEventListener('click', () => {
        document.getElementById('inputVoterId').value = voter.voter_id;
        document.getElementById('inputFullName').value = voter.full_name;
        document.getElementById('inputDob').value = voter.dob;
        resetVerificationChecksOnly();
        renderVoterPresets();
        renderVirtualIdPreview();
      });
      container.appendChild(btn);
    });
  }

  function renderVirtualIdPreview() {
    const id = document.getElementById('inputVoterId').value.trim() || '—';
    const name = document.getElementById('inputFullName').value.trim() || '—';
    const dob = document.getElementById('inputDob').value.trim() || '—';
    const matched = state.voters.find((v) => v.voter_id.toUpperCase() === id.toUpperCase());

    document.getElementById('previewCardId').textContent = id;
    document.getElementById('previewCardName').textContent = name;
    document.getElementById('previewCardDob').textContent = dob;
    document.getElementById('previewCardConstituency').textContent = matched
      ? `${matched.constituency} (${matched.constituency_code})`
      : 'Custom / Unregistered Lookup Target';
  }

  function renderVoterElectionLock() {
    if (!state.overview) return;
    const electionState = state.overview.election.state;
    const banner = document.getElementById('voterElectionLockBanner');
    const msg = document.getElementById('voterElectionLockMsg');

    if (electionState === 'active') {
      banner.classList.add('hidden');
    } else {
      banner.classList.remove('hidden');
      msg.textContent =
        electionState === 'paused'
          ? 'The administrator has paused voting. Credential issuance and ballot submission are temporarily suspended.'
          : 'This election has concluded. You may inspect results and audit trails in the Auditor Explorer.';
      window.VoteChainHelpDesk?.attachInlineSolveButton(
        banner,
        msg.textContent,
        electionState === 'paused' ? 'election paused' : 'election concluded'
      );
    }

    const submitBtn = document.getElementById('submitBallotBtn');
    if (submitBtn) {
      submitBtn.disabled = electionState !== 'active' || !state.voterFlow.selectedChoiceId;
    }
  }

  function updateSimCheckTile(tileId, statusId, passed, detailId, detailText) {
    const tile = document.getElementById(tileId);
    const pill = document.getElementById(statusId);
    tile.classList.toggle('passed', passed);
    pill.classList.toggle('passed', passed);
    pill.classList.toggle('pending', !passed);
    pill.textContent = passed ? t('status.passed') : t('status.pending');
    if (detailText) {
      document.getElementById(detailId).textContent = detailText;
    }
    window.VoteChainHelpDesk?.refreshPreflight();
  }

  function clearLivenessTimers() {
    if (Array.isArray(state.voterFlow.livenessTimers)) {
      state.voterFlow.livenessTimers.forEach((id) => clearTimeout(id));
      state.voterFlow.livenessTimers = [];
    }
    if (state.voterFlow.blinkMonitorTimer) {
      clearInterval(state.voterFlow.blinkMonitorTimer);
      state.voterFlow.blinkMonitorTimer = null;
    }
  }

  function updateBlinkDotsUi(count) {
    const safeCount = Math.max(0, Math.min(2, Number(count) || 0));
    ['blinkDot1', 'simBlinkDot1'].forEach((id) => {
      document.getElementById(id)?.classList.toggle('done', safeCount >= 1);
    });
    ['blinkDot2', 'simBlinkDot2'].forEach((id) => {
      document.getElementById(id)?.classList.toggle('done', safeCount >= 2);
    });
    const counterEl = document.getElementById('livenessCameraCounter');
    if (counterEl) {
      counterEl.textContent = `Blinks: ${safeCount} / ${state.voterFlow.livenessRequiredBlinks}`;
    }
  }

  function resetVerificationChecksOnly() {
    clearLivenessTimers();
    stopCameraStream();
    state.voterFlow.ocrVerified = false;
    state.voterFlow.livenessVerified = false;
    state.voterFlow.livenessBlinkCount = 0;
    state.voterFlow.selfieCaptured = false;
    state.voterFlow.gpsVerified = false;
    state.voterFlow.geoCoords = null;
    updateBlinkDotsUi(0);
    document.getElementById('livenessCameraWrap')?.classList.remove('approved');
    document.getElementById('livenessCameraWrap')?.classList.add('hidden');
    document.getElementById('livenessSimFrame')?.classList.add('hidden');
    document.getElementById('livenessSelfieCanvas')?.classList.add('hidden');
    document.getElementById('livenessVideo')?.classList.remove('hidden');
    document.getElementById('retakeCameraBtn')?.classList.add('hidden');
    document.getElementById('manualBlinkBtn')?.classList.remove('hidden');
    document.getElementById('stopCameraBtn')?.classList.remove('hidden');
    updateSimCheckTile('tileOcr', 'statusOcr', false, 'detailOcr', t('voter.ocrDesc'));
    updateSimCheckTile('tileLiveness', 'statusLiveness', false, 'detailLiveness', t('voter.livenessDesc'));
    updateSimCheckTile('tileGps', 'statusGps', false, 'detailGps', t('voter.gpsDesc'));
    document.getElementById('livenessStage').classList.add('hidden');
    document.getElementById('step1Feedback').classList.add('hidden');
  }

  function resetFullVoterJourney() {
    resetVerificationChecksOnly();
    window.VoteChainHelpDesk?.clearError();
    state.voterFlow.verifiedVoter = null;
    state.voterFlow.credential = null;
    state.voterFlow.selectedChoiceId = null;
    state.voterFlow.blindingSalt = generateHexSalt(16);
    state.voterFlow.receipt = null;

    document.getElementById('credPendingState').classList.remove('hidden');
    document.getElementById('credIssuedState').classList.add('hidden');
    document.getElementById('issueCredentialBtn').classList.remove('hidden');
    document.getElementById('proceedToBallotBtn').classList.add('hidden');
    document.getElementById('step2Feedback').classList.add('hidden');
    document.getElementById('step3Feedback').classList.add('hidden');
    document.getElementById('duplicateTestFeedback').classList.add('hidden');
    document.getElementById('previewMaskedDigest').textContent = 'Select a candidate to preview...';
    setVoterStep(1);
    renderBallotCandidates();
  }

  function runSimulatedOcr() {
    const beam = document.getElementById('ocrScanBeam');
    beam.classList.remove('hidden');
    setTimeout(() => {
      beam.classList.add('hidden');
      const id = document.getElementById('inputVoterId').value.trim().toUpperCase();
      const name = document.getElementById('inputFullName').value.trim();
      state.voterFlow.ocrVerified = true;
      updateSimCheckTile(
        'tileOcr',
        'statusOcr',
        true,
        'detailOcr',
        `Simulated OCR extracted: ${name} (${id}) — 99.4% confidence`
      );
    }, 650);
  }

  function captureCameraSelfieSnapshot(video) {
    const selfieCanvas = document.getElementById('livenessSelfieCanvas');
    if (!selfieCanvas || !video || !video.videoWidth || !video.videoHeight) return false;
    const ctx = selfieCanvas.getContext('2d');
    if (!ctx) return false;
    ctx.clearRect(0, 0, selfieCanvas.width, selfieCanvas.height);
    ctx.drawImage(video, 0, 0, selfieCanvas.width, selfieCanvas.height);
    selfieCanvas.classList.remove('hidden');
    video.classList.add('hidden');
    state.voterFlow.selfieCaptured = true;
    return true;
  }

  function recordLivenessBlink(source = 'camera') {
    if (state.voterFlow.livenessVerified) return;
    const next = Math.min(
      state.voterFlow.livenessRequiredBlinks,
      (state.voterFlow.livenessBlinkCount || 0) + 1
    );
    state.voterFlow.livenessBlinkCount = next;
    updateBlinkDotsUi(next);

    const hintEl = document.getElementById('livenessCameraHint');
    const wrapEl = document.getElementById('livenessCameraWrap');

    if (next < state.voterFlow.livenessRequiredBlinks) {
      state.voterFlow.livenessVerified = false;
      if (hintEl) {
        hintEl.textContent = 'Blink 1 of 2 detected — blink one more time to capture & approve your selfie.';
      }
      updateSimCheckTile(
        'tileLiveness',
        'statusLiveness',
        false,
        'detailLiveness',
        `Blink 1/2 recorded (${source}) — Waiting for 2nd eye blink before approving selfie.`
      );
      return;
    }

    // Strictly approve human selfie only once 2 blinks have been completed
    clearLivenessTimers();
    const video = document.getElementById('livenessVideo');
    const captured = source === 'sim' ? false : captureCameraSelfieSnapshot(video);
    stopCameraStream({ keepStage: true });

    if (wrapEl && source !== 'sim') {
      wrapEl.classList.add('approved');
    }
    document.getElementById('manualBlinkBtn')?.classList.add('hidden');
    document.getElementById('stopCameraBtn')?.classList.add('hidden');
    if (source !== 'sim') {
      document.getElementById('retakeCameraBtn')?.classList.remove('hidden');
    }
    if (hintEl && source !== 'sim') {
      hintEl.textContent = captured
        ? '2/2 blinks verified — selfie captured & approved locally (raw video discarded).'
        : '2/2 blinks verified — human selfie approved.';
    }

    state.voterFlow.livenessVerified = true;
    updateSimCheckTile(
      'tileLiveness',
      'statusLiveness',
      true,
      'detailLiveness',
      source === 'sim'
        ? '2/2 eye blinks verified (simulation) — liveness & selfie passed (0.98 score).'
        : 'Live 2/2 eye-blink liveness verified — human selfie captured & approved.'
    );
  }

  function runSimulatedLiveness() {
    clearLivenessTimers();
    stopCameraStream();
    const stage = document.getElementById('livenessStage');
    const cameraWrap = document.getElementById('livenessCameraWrap');
    const simFrame = document.getElementById('livenessSimFrame');
    const labelEl = document.getElementById('livenessProgressLabel');
    const leftEye = document.getElementById('simEyeLeft');
    const rightEye = document.getElementById('simEyeRight');

    cameraWrap?.classList.add('hidden');
    cameraWrap?.classList.remove('approved');
    simFrame?.classList.remove('hidden');
    stage.classList.remove('hidden');

    state.voterFlow.livenessVerified = false;
    state.voterFlow.livenessBlinkCount = 0;
    state.voterFlow.selfieCaptured = false;
    updateBlinkDotsUi(0);

    if (labelEl) labelEl.textContent = 'Starting 2-blink liveness check (0/2)...';
    updateSimCheckTile(
      'tileLiveness',
      'statusLiveness',
      false,
      'detailLiveness',
      'Waiting for 2 eye blinks (0/2) before approving selfie...'
    );

    const pulseSimEyes = (close) => {
      leftEye?.classList.toggle('closed', close);
      rightEye?.classList.toggle('closed', close);
    };
    pulseSimEyes(false);

    return new Promise((resolve) => {
      const t1 = setTimeout(() => {
        pulseSimEyes(true);
      }, 300);
      const t2 = setTimeout(() => {
        pulseSimEyes(false);
        recordLivenessBlink('sim');
        if (labelEl) labelEl.textContent = 'Blink 1/2 detected — waiting for 2nd blink...';
      }, 450);
      const t3 = setTimeout(() => {
        pulseSimEyes(true);
      }, 840);
      const t4 = setTimeout(() => {
        pulseSimEyes(false);
        recordLivenessBlink('sim');
        if (labelEl) labelEl.textContent = 'Liveness verified: 2/2 eye blinks approved (0.98 confidence)';
        resolve();
      }, 990);
      state.voterFlow.livenessTimers.push(t1, t2, t3, t4);
    });
  }

  function startCameraBlinkDetector(video) {
    const analysisCanvas = document.createElement('canvas');
    analysisCanvas.width = 64;
    analysisCanvas.height = 48;
    const ctx = analysisCanvas.getContext('2d', { willReadFrequently: true });
    if (!ctx) return;

    let baselineStd = null;
    let baselineForehead = null;
    let dipStartedAt = 0;
    let lastBlinkAt = 0;

    state.voterFlow.blinkMonitorTimer = setInterval(() => {
      if (!state.voterFlow.cameraStream || state.voterFlow.livenessVerified) {
        clearLivenessTimers();
        return;
      }
      if (!video || video.readyState < 2 || !video.videoWidth) return;

      ctx.drawImage(video, 0, 0, analysisCanvas.width, analysisCanvas.height);
      const frame = ctx.getImageData(0, 0, analysisCanvas.width, analysisCanvas.height).data;

      // Sample eye-band rectangle (x: 16..48, y: 14..23) & forehead stabilizer band (x: 20..44, y: 6..12)
      let eyeSum = 0;
      let eyeSq = 0;
      let eyeCount = 0;
      for (let y = 14; y <= 23; y += 1) {
        for (let x = 16; x <= 48; x += 1) {
          const i = (y * analysisCanvas.width + x) * 4;
          const lum = 0.299 * frame[i] + 0.587 * frame[i + 1] + 0.114 * frame[i + 2];
          eyeSum += lum;
          eyeSq += lum * lum;
          eyeCount += 1;
        }
      }

      let foreheadSum = 0;
      let foreheadCount = 0;
      for (let y = 6; y <= 11; y += 1) {
        for (let x = 20; x <= 44; x += 1) {
          const i = (y * analysisCanvas.width + x) * 4;
          const lum = 0.299 * frame[i] + 0.587 * frame[i + 1] + 0.114 * frame[i + 2];
          foreheadSum += lum;
          foreheadCount += 1;
        }
      }

      const eyeMean = eyeSum / Math.max(eyeCount, 1);
      const eyeVar = Math.max(0, eyeSq / Math.max(eyeCount, 1) - eyeMean * eyeMean);
      const eyeStd = Math.sqrt(eyeVar);
      const foreheadMean = foreheadSum / Math.max(foreheadCount, 1);

      if (baselineStd === null) {
        baselineStd = eyeStd;
        baselineForehead = foreheadMean;
        return;
      }

      const lightingShift = Math.abs(foreheadMean - baselineForehead);
      baselineForehead = baselineForehead * 0.9 + foreheadMean * 0.1;

      // Ignore sudden room brightness changes or large camera shakes
      if (lightingShift > 16) {
        dipStartedAt = 0;
        baselineStd = eyeStd;
        return;
      }

      const now = Date.now();
      const dipThreshold = baselineStd * 0.88;
      const recoverThreshold = baselineStd * 0.94;

      if (!dipStartedAt) {
        if (eyeStd < dipThreshold && baselineStd > 6 && now - lastBlinkAt > 420) {
          dipStartedAt = now;
        } else {
          baselineStd = baselineStd * 0.88 + eyeStd * 0.12;
        }
      } else {
        const dipDuration = now - dipStartedAt;
        if (eyeStd >= recoverThreshold && dipDuration >= 70 && dipDuration <= 650) {
          dipStartedAt = 0;
          lastBlinkAt = now;
          recordLivenessBlink('camera');
        } else if (dipDuration > 700) {
          dipStartedAt = 0;
          baselineStd = baselineStd * 0.7 + eyeStd * 0.3;
        }
      }
    }, 75);
  }

  async function tryLiveCameraLiveness() {
    clearLivenessTimers();
    stopCameraStream();
    const stage = document.getElementById('livenessStage');
    const cameraWrap = document.getElementById('livenessCameraWrap');
    const simFrame = document.getElementById('livenessSimFrame');
    const video = document.getElementById('livenessVideo');
    const selfieCanvas = document.getElementById('livenessSelfieCanvas');
    const hintEl = document.getElementById('livenessCameraHint');

    stage.classList.remove('hidden');
    simFrame?.classList.add('hidden');
    cameraWrap?.classList.remove('hidden', 'approved');
    selfieCanvas?.classList.add('hidden');
    video.classList.remove('hidden');
    document.getElementById('retakeCameraBtn')?.classList.add('hidden');
    document.getElementById('manualBlinkBtn')?.classList.remove('hidden');
    document.getElementById('stopCameraBtn')?.classList.remove('hidden');

    state.voterFlow.livenessVerified = false;
    state.voterFlow.livenessBlinkCount = 0;
    state.voterFlow.selfieCaptured = false;
    updateBlinkDotsUi(0);

    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      if (hintEl) {
        hintEl.textContent = 'Camera API unavailable in this browser context. Allow webcam on localhost/HTTPS or run 2-blink simulation.';
      }
      updateSimCheckTile(
        'tileLiveness',
        'statusLiveness',
        false,
        'detailLiveness',
        'Camera API unavailable — selfie NOT approved until 2 eye blinks are completed.'
      );
      showToast('Camera API unavailable here — allow camera in a modern browser or click Simulate Liveness.');
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'user', width: { ideal: 320 }, height: { ideal: 240 } },
        audio: false,
      });
      state.voterFlow.cameraStream = stream;
      video.srcObject = stream;
      await video.play().catch(() => {});

      if (hintEl) {
        hintEl.textContent = 'Camera live! Align eyes inside the dashed line and blink 2 times to approve selfie.';
      }
      updateSimCheckTile(
        'tileLiveness',
        'statusLiveness',
        false,
        'detailLiveness',
        'Camera access granted — Waiting for 2 eye blinks (0/2) to capture & approve selfie.'
      );
      startCameraBlinkDetector(video);
    } catch (err) {
      const deniedMsg =
        err && err.name === 'NotAllowedError'
          ? 'Camera permission denied. Allow camera access in your browser bar and click Use Camera again.'
          : 'No webcam accessible here. Connect/allow camera or use 2-blink Simulate Liveness.';
      if (hintEl) hintEl.textContent = deniedMsg;
      updateSimCheckTile(
        'tileLiveness',
        'statusLiveness',
        false,
        'detailLiveness',
        `${deniedMsg} Selfie remains Pending until 2 blinks pass.`
      );
      showToast(deniedMsg, 'error');
    }
  }

  function stopCameraStream(opts = {}) {
    clearLivenessTimers();
    if (state.voterFlow.cameraStream) {
      state.voterFlow.cameraStream.getTracks().forEach((tr) => tr.stop());
      state.voterFlow.cameraStream = null;
    }
    const video = document.getElementById('livenessVideo');
    if (video && !opts.keepStage) {
      video.srcObject = null;
    }
  }

  function runSimulatedGps() {
    const id = document.getElementById('inputVoterId').value.trim().toUpperCase();
    const matched = state.voters.find((v) => v.voter_id.toUpperCase() === id);
    const geo = matched ? matched.allowed_geo : { lat: 12.9716, lng: 77.5946, radius_km: 25 };
    const zone = matched ? matched.constituency : 'Authorized Demo Geofence';
    state.voterFlow.gpsVerified = true;
    state.voterFlow.geoCoords = geo;
    updateSimCheckTile(
      'tileGps',
      'statusGps',
      true,
      'detailGps',
      `Simulated GPS locked: ${zone} (${geo.lat.toFixed(4)}° N, ${geo.lng.toFixed(4)}° E • within ${geo.radius_km} km).`
    );
  }

  function runOutOfZoneGpsTest() {
    const spoofGeo = { lat: 34.0837, lng: 74.7973, radius_km: 25 };
    state.voterFlow.gpsVerified = true;
    state.voterFlow.geoCoords = spoofGeo;
    updateSimCheckTile(
      'tileGps',
      'statusGps',
      true,
      'detailGps',
      `Test coordinates staged outside constituency (${spoofGeo.lat.toFixed(4)}° N, ${spoofGeo.lng.toFixed(4)}° E) — submit to verify geofence fraud blocking.`
    );
  }

  function setFeedbackErrorWithHelpDesk(box, text, queryHint = '') {
    box.className = 'feedback-box error';
    box.textContent = text;
    box.classList.remove('hidden');
    window.VoteChainHelpDesk?.reportError(text);
    window.VoteChainHelpDesk?.attachInlineSolveButton(box, text, queryHint);
  }

  async function verifyEligibilityInMongoDB() {
    const box = document.getElementById('step1Feedback');
    const payload = {
      voter_id: document.getElementById('inputVoterId').value.trim(),
      full_name: document.getElementById('inputFullName').value.trim(),
      dob: document.getElementById('inputDob').value.trim(),
      ocr_verified: state.voterFlow.ocrVerified,
      liveness_verified: state.voterFlow.livenessVerified,
      liveness_blink_count: state.voterFlow.livenessBlinkCount || 0,
      gps_verified: state.voterFlow.gpsVerified,
      geo_coords: state.voterFlow.geoCoords,
    };

    try {
      const res = await api('/api/voter/verify', { method: 'POST', body: payload });
      state.voterFlow.verifiedVoter = res.voter;
      window.VoteChainHelpDesk?.clearError();

      document.getElementById('credVoterName').textContent = res.voter.full_name;
      document.getElementById('credVoterId').textContent = res.voter.voter_id;
      document.getElementById('credConstituency').textContent = `${res.voter.constituency} (${res.voter.constituency_code})`;

      box.className = 'feedback-box success';
      box.textContent = res.already_has_credential
        ? 'MongoDB match confirmed. Note: This voter already claimed a credential—proceeding will test duplicate blocking.'
        : 'Eligibility verified in MongoDB! Proceeding to anonymous credential issuance...';
      box.classList.remove('hidden');

      setTimeout(() => {
        setVoterStep(2);
      }, 450);
    } catch (err) {
      setFeedbackErrorWithHelpDesk(box, err.message);
      if (err.data?.fraud_flagged) {
        await refreshAllData();
      }
    }
  }

  async function issueAnonymousCredential() {
    if (!state.voterFlow.verifiedVoter) return;
    const box = document.getElementById('step2Feedback');
    try {
      const res = await api('/api/voter/credential', {
        method: 'POST',
        body: { voter_id: state.voterFlow.verifiedVoter.voter_id },
      });
      state.voterFlow.credential = res;
      window.VoteChainHelpDesk?.clearError();

      document.getElementById('credPendingState').classList.add('hidden');
      document.getElementById('credIssuedState').classList.remove('hidden');
      document.getElementById('credTokenVal').textContent = res.credential_token;
      document.getElementById('credNullifierVal').textContent = res.nullifier_hash;
      document.getElementById('previewBallotNullifier').textContent = res.nullifier_hash;
      document.getElementById('previewBlindingSalt').textContent = state.voterFlow.blindingSalt;

      document.getElementById('issueCredentialBtn').classList.add('hidden');
      document.getElementById('proceedToBallotBtn').classList.remove('hidden');

      box.className = 'feedback-box success';
      box.textContent = `Credential issued at Audit Block #${res.audit_block.index}. ${res.privacy_guarantee}`;
      box.classList.remove('hidden');

      await refreshAllData();
    } catch (err) {
      const msg = err.data?.duplicate_rejected
        ? `DUPLICATE BLOCKED (Audit Block #${err.data.audit_block.index}): ${err.message}`
        : err.message;
      setFeedbackErrorWithHelpDesk(box, msg);
      await refreshAllData();
    }
  }

  function renderBallotCandidates() {
    const container = document.getElementById('ballotCandidateList');
    if (!container || !state.overview) return;
    container.innerHTML = '';

    const activeSeatCode =
      state.voterFlow.credential?.seat_code ||
      state.voterFlow.verifiedVoter?.constituency_code ||
      'KA-BLR-01';
    const seatBadge = document.getElementById('ballotSeatBadge');
    if (seatBadge) {
      seatBadge.textContent = activeSeatCode;
    }

    const seats = state.overview.election.seats || [];
    const matchedSeat = seats.find((s) => s.seat_code === activeSeatCode);
    const seatCandMap = new Map(
      (matchedSeat?.candidates || []).map((sc) => [sc.id, sc])
    );

    state.overview.election.candidates.forEach((baseCand) => {
      const seatCand = seatCandMap.get(baseCand.id);
      const displayName = seatCand ? seatCand.name : baseCand.name;
      const displayParty = seatCand ? seatCand.party : baseCand.party;

      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'candidate-card';
      btn.dataset.choiceId = baseCand.id;
      if (state.voterFlow.selectedChoiceId === baseCand.id) {
        btn.classList.add('selected');
      }
      btn.innerHTML = `
        <span class="candidate-radio" aria-hidden="true"></span>
        <div class="candidate-body">
          <strong>${escapeHtml(displayName)}</strong>
          <div class="candidate-party">${escapeHtml(displayParty)}</div>
          <p class="candidate-platform">${escapeHtml(baseCand.platform)}</p>
        </div>
      `;
      btn.addEventListener('click', async () => {
        state.voterFlow.selectedChoiceId = baseCand.id;
        renderBallotCandidates();
        renderVoterElectionLock();
        const digest = await sha256Hex(`MASKED_CHOICE|${baseCand.id}|${state.voterFlow.blindingSalt}`);
        document.getElementById('previewMaskedDigest').textContent = digest;
      });
      container.appendChild(btn);
    });
  }

  async function submitMaskedBallot() {
    if (!state.voterFlow.credential || !state.voterFlow.selectedChoiceId) return;
    const box = document.getElementById('step3Feedback');
    try {
      const res = await api('/api/voter/ballot', {
        method: 'POST',
        body: {
          nullifier_hash: state.voterFlow.credential.nullifier_hash,
          choice_id: state.voterFlow.selectedChoiceId,
          blinding_salt: state.voterFlow.blindingSalt,
        },
      });
      state.voterFlow.receipt = res.receipt;
      window.VoteChainHelpDesk?.clearError();
      renderReceiptStep(res.receipt);
      setVoterStep(4);
      showToast(`Ballot committed at Audit Block #${res.receipt.block_index}`);
      await refreshAllData();
    } catch (err) {
      setFeedbackErrorWithHelpDesk(box, err.message);
      await refreshAllData();
    }
  }

  function renderReceiptStep(receipt) {
    document.getElementById('receiptIdDisplay').textContent = receipt.receipt_id;
    document.getElementById('receiptCommitmentHash').textContent = receipt.commitment_hash;
    document.getElementById('receiptMaskedHash').textContent = receipt.masked_ballot_hash;
    document.getElementById('receiptBlockIndex').textContent = `Block #${receipt.block_index}`;
    document.getElementById('receiptTimestamp').textContent = receipt.committed_at;
    document.getElementById('receiptBlockHash').textContent = receipt.block_hash;
  }

  async function testDuplicateBallotAttack() {
    if (!state.voterFlow.credential) return;
    const box = document.getElementById('duplicateTestFeedback');
    try {
      await api('/api/voter/ballot', {
        method: 'POST',
        body: {
          nullifier_hash: state.voterFlow.credential.nullifier_hash,
          choice_id: state.voterFlow.selectedChoiceId || 'cand_civic_open',
          blinding_salt: generateHexSalt(16),
        },
      });
    } catch (err) {
      const msg = `DEFENSE VERIFIED — Duplicate Attempt Blocked (HTTP ${err.status}): ${err.message} Logged to Audit Block #${err.data?.audit_block?.index ?? '—'}.`;
      setFeedbackErrorWithHelpDesk(box, msg, 'double vote nullifier ballot rejected');
      showToast('Duplicate ballot attempt blocked & logged!', false);
      await refreshAllData();
    }
  }

  /* ============================================================================
     SHARED SECTOR MOBILE + OTP LOGIN CONTROLLER (ADMIN & AUDITOR)
     ============================================================================ */
  function stopSectorOtpTimer(sector) {
    const flow = state.sectorAuthFlows[sector];
    if (flow.timerId) {
      clearInterval(flow.timerId);
      flow.timerId = null;
    }
  }

  function startSectorOtpTimer(sector, expiresAtIso) {
    stopSectorOtpTimer(sector);
    const cfg = SECTORS[sector];
    const flow = state.sectorAuthFlows[sector];
    const targetMs = Date.parse(expiresAtIso);
    flow.expiresAtMs = targetMs;

    const updateClock = () => {
      const diffSec = Math.max(0, Math.floor((targetMs - Date.now()) / 1000));
      const mins = String(Math.floor(diffSec / 60)).padStart(2, '0');
      const secs = String(diffSec % 60).padStart(2, '0');
      const el = document.getElementById(cfg.otpCountdownId);
      if (el) el.textContent = `${mins}:${secs}`;
      if (diffSec <= 0) {
        stopSectorOtpTimer(sector);
      }
    };
    updateClock();
    flow.timerId = setInterval(updateClock, 1000);
  }

  function getSectorOtpInputs(sector) {
    const cfg = SECTORS[sector];
    return Array.from(document.querySelectorAll(`#${cfg.otpDigitsId} .otp-digit`));
  }

  function clearSectorOtpInputs(sector) {
    getSectorOtpInputs(sector).forEach((inp) => {
      inp.value = '';
    });
  }

  function getSectorOtpCode(sector) {
    return getSectorOtpInputs(sector)
      .map((inp) => inp.value.trim())
      .join('');
  }

  function fillSectorOtpInputs(sector, code) {
    const digits = String(code || '').replace(/\D/g, '').slice(0, 6);
    getSectorOtpInputs(sector).forEach((inp, idx) => {
      inp.value = digits[idx] || '';
    });
  }

  function renderSectorPresetChips(sector) {
    const cfg = SECTORS[sector];
    const container = document.getElementById(cfg.presetChipsId);
    if (!container) return;
    const currentMob = document.getElementById(cfg.mobileInputId).value.trim();
    container.innerHTML = '';

    (state.sectorDirectories[sector] || []).forEach((usr) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'preset-chip';
      if (usr.mobile_number === currentMob) btn.classList.add('selected');
      btn.innerHTML = `<strong>${escapeHtml(usr.full_name)}</strong> <span>(${escapeHtml(usr.role)} • ${escapeHtml(usr.mobile_number)})</span>`;
      btn.addEventListener('click', () => {
        document.getElementById(cfg.mobileInputId).value = usr.mobile_number;
        resetSectorOtpStep(sector);
        renderSectorPresetChips(sector);
      });
      container.appendChild(btn);
    });

    const unregBtn = document.createElement('button');
    unregBtn.type = 'button';
    unregBtn.className = 'preset-chip already-voted';
    if (currentMob === cfg.unregSample) unregBtn.classList.add('selected');
    unregBtn.innerHTML = `<strong>Unregistered Test</strong> <span>(${escapeHtml(cfg.unregSample)} • Blocked)</span>`;
    unregBtn.addEventListener('click', () => {
      document.getElementById(cfg.mobileInputId).value = cfg.unregSample;
      resetSectorOtpStep(sector);
      renderSectorPresetChips(sector);
    });
    container.appendChild(unregBtn);
  }

  function resetSectorOtpStep(sector) {
    const cfg = SECTORS[sector];
    const flow = state.sectorAuthFlows[sector];
    stopSectorOtpTimer(sector);
    flow.challengeId = null;
    flow.demoOtp = '';
    clearSectorOtpInputs(sector);
    document.getElementById(cfg.otpPanelId).classList.add('hidden');
    document.getElementById(cfg.demoSmsBoxId).classList.add('hidden');
    document.getElementById(cfg.feedbackId).classList.add('hidden');
    document.getElementById(cfg.mobileInputId).disabled = false;
    document.getElementById(cfg.requestBtnId).disabled = false;
  }

  async function requestSectorOtp(sector, e) {
    if (e) e.preventDefault();
    const cfg = SECTORS[sector];
    const flow = state.sectorAuthFlows[sector];
    const mobile = document.getElementById(cfg.mobileInputId).value.trim();
    const feedback = document.getElementById(cfg.feedbackId);
    feedback.classList.add('hidden');

    try {
      const res = await api(`/api/${sector}/auth/request-otp`, {
        method: 'POST',
        body: { mobile_number: mobile },
      });
      flow.challengeId = res.challenge_id;
      flow.mobileNumber = mobile;
      flow.maskedMobile = res.masked_mobile;
      flow.demoOtp = res.demo_otp_preview || '';

      const preview = res.officer_preview || res.admin_preview;
      document.getElementById(cfg.otpTargetId).textContent = res.masked_mobile;
      document.getElementById(cfg.otpOfficerMetaId).textContent = preview
        ? `(${preview.full_name} • ${preview.role})`
        : '';
      document.getElementById(cfg.mobileInputId).disabled = true;
      document.getElementById(cfg.requestBtnId).disabled = true;
      document.getElementById(cfg.otpPanelId).classList.remove('hidden');

      const smsBox = document.getElementById(cfg.demoSmsBoxId);
      if (res.delivery_mode === 'demo_simulated_sms' && res.demo_otp_preview) {
        document.getElementById(cfg.demoSmsCodeId).textContent = res.demo_otp_preview;
        smsBox.classList.remove('hidden');
      } else {
        smsBox.classList.add('hidden');
      }

      clearSectorOtpInputs(sector);
      startSectorOtpTimer(sector, res.expires_at);
      const firstDigit = getSectorOtpInputs(sector)[0];
      if (firstDigit) firstDigit.focus();

      showToast(`OTP dispatched to registered mobile ${res.masked_mobile}.`);
      await refreshAllData();
    } catch (err) {
      feedback.className = 'feedback-box error';
      feedback.textContent = err.message;
      feedback.classList.remove('hidden');
      await refreshAllData();
    }
  }

  async function verifySectorOtp(sector, e) {
    e.preventDefault();
    const cfg = SECTORS[sector];
    const flow = state.sectorAuthFlows[sector];
    const otpCode = getSectorOtpCode(sector);
    const feedback = document.getElementById(cfg.feedbackId);
    if (otpCode.length !== 6) {
      feedback.className = 'feedback-box error';
      feedback.textContent = 'Please enter all 6 digits of the OTP code.';
      feedback.classList.remove('hidden');
      return;
    }

    try {
      const res = await api(`/api/${sector}/auth/verify-otp`, {
        method: 'POST',
        body: {
          mobile_number: flow.mobileNumber || document.getElementById(cfg.mobileInputId).value.trim(),
          challenge_id: flow.challengeId,
          otp_code: otpCode,
        },
      });
      const officer = res.officer || res.admin;
      saveStoredSectorSession(sector, {
        session_token: res.session_token,
        officer,
        expires_at: res.expires_at,
      });
      resetSectorOtpStep(sector);
      showToast(`Welcome, ${officer.full_name}. ${cfg.label} unlocked.`);
      await refreshAllData();

      if (sector === 'auditor' && state.pendingExplorerCommitment) {
        const pendingHash = state.pendingExplorerCommitment;
        state.pendingExplorerCommitment = null;
        document.getElementById('commitmentSearchInput').value = pendingHash;
        await verifyCommitmentHash(pendingHash);
      }
    } catch (err) {
      feedback.className = 'feedback-box error';
      feedback.textContent = err.message;
      feedback.classList.remove('hidden');
    }
  }

  async function logoutSector(sector) {
    const cfg = SECTORS[sector];
    try {
      await api(`/api/${sector}/auth/logout`, { method: 'POST', body: {}, sector });
    } catch {
      // Clear local session regardless of server status
    }
    saveStoredSectorSession(sector, null);
    if (sector === 'admin') {
      state.duplicates = [];
      state.gpsTelemetry = null;
    } else {
      state.explorer = null;
    }
    resetSectorOtpStep(sector);
    renderAdminModule();
    renderExplorerModule();
    showToast(`${cfg.label} locked.`);
  }

  function renderSectorGateShell(sector) {
    const cfg = SECTORS[sector];
    const session = state.sectorSessions[sector];
    const isAuthenticated = Boolean(session?.session_token);
    const lockBadge = document.getElementById(cfg.navLockId);
    if (lockBadge) {
      lockBadge.textContent = isAuthenticated ? 'OPEN' : 'LOCKED';
      lockBadge.classList.toggle('unlocked', isAuthenticated);
      lockBadge.classList.toggle('locked', !isAuthenticated);
    }

    document.getElementById(cfg.gateId).classList.toggle('hidden', isAuthenticated);
    document.getElementById(cfg.bodyId).classList.toggle('hidden', !isAuthenticated);

    if (!isAuthenticated) {
      renderSectorPresetChips(sector);
      return false;
    }

    const officer = session.officer || session.admin;
    document.getElementById(cfg.officerLabelId).textContent =
      `${officer.full_name} • ${officer.role} (${officer.masked_mobile})`;
    return true;
  }

  /* ============================================================================
     MODULE 2: ELECTION ADMINISTRATION
     ============================================================================ */
  function renderAdminModule() {
    if (!renderSectorGateShell('admin')) return;
    if (!state.overview) return;
    renderAdminGpsDashboard();
    const { election, metrics } = state.overview;

    document.getElementById('adminKpiEligible').textContent = metrics.eligible_voters;
    document.getElementById('adminKpiCredentials').textContent = metrics.credentials_issued;
    document.getElementById('adminKpiBallots').textContent = metrics.committed_ballots;
    document.getElementById('adminKpiTurnout').textContent = `${metrics.turnout_percent}% turnout`;
    document.getElementById('adminKpiDuplicates').textContent = metrics.rejected_duplicates;

    document.querySelectorAll('.state-btn').forEach((btn) => {
      btn.classList.toggle('active', btn.dataset.state === election.state);
    });

    const tbody = document.getElementById('adminVotersTableBody');
    tbody.innerHTML = '';
    state.voters.forEach((v) => {
      const tr = document.createElement('tr');
      const statusBadge = v.credential_issued
        ? '<span class="badge badge-emerald">Credential Issued</span>'
        : v.verified
        ? '<span class="badge badge-cyan">Verified</span>'
        : '<span class="badge badge-amber">Registered</span>';

      tr.innerHTML = `
        <td><code>${escapeHtml(v.voter_id)}</code></td>
        <td>
          <strong>${escapeHtml(v.full_name)}</strong>
          <div class="muted" style="font-size:0.72rem">${escapeHtml(v.constituency)}</div>
        </td>
        <td>${statusBadge}</td>
        <td><span class="badge badge-emerald">UNLINKED</span></td>
      `;
      tbody.appendChild(tr);
    });

    const dupFeed = document.getElementById('adminDuplicatesFeed');
    dupFeed.innerHTML = '';
    if (!state.duplicates.length) {
      dupFeed.innerHTML = '<p class="muted">No duplicate attempts recorded yet.</p>';
      return;
    }
    state.duplicates.forEach((dup) => {
      const div = document.createElement('div');
      div.className = 'dup-item';
      div.innerHTML = `
        <div class="dup-item-head">
          <strong>${escapeHtml(dup.attempt_type)}</strong>
          <span>Block #${dup.block_index}</span>
        </div>
        <p>${escapeHtml(dup.reason)}</p>
        <small>Ref: ${escapeHtml(dup.masked_subject_ref)} • ${escapeHtml(dup.blocked_at)}</small>
      `;
      dupFeed.appendChild(div);
    });
  }

  async function setElectionLifecycleState(nextState) {
    try {
      await api('/api/admin/state', { method: 'POST', body: { state: nextState } });
      showToast(`Election state transitioned to ${nextState.toUpperCase()}.`);
      await refreshAllData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function registerNewVoter(e) {
    e.preventDefault();
    const payload = {
      voter_id: document.getElementById('regVoterId').value.trim(),
      full_name: document.getElementById('regFullName').value.trim(),
      dob: document.getElementById('regDob').value.trim(),
      constituency: document.getElementById('regConstituency').value.trim(),
      constituency_code: document.getElementById('regCode').value.trim(),
    };
    try {
      await api('/api/voters/register', { method: 'POST', body: payload });
      document.getElementById('registerVoterDrawer').classList.add('hidden');
      e.target.reset();
      showToast(`Voter ${payload.voter_id.toUpperCase()} added to MongoDB registry.`);
      await refreshAllData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function resetDemoState() {
    try {
      await api('/api/admin/reset', { method: 'POST', body: {} });
      resetFullVoterJourney();
      document.getElementById('tamperSimulationBanner').classList.add('hidden');
      document.getElementById('commitmentVerifyResult').classList.add('hidden');
      showToast('Demo state reset to clean 2026 seed dataset.');
      await refreshAllData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  /* ============================================================================
     MODULE 3: AUDITOR & BLOCKCHAIN EXPLORER
     ============================================================================ */
  function renderExplorerModule() {
    if (!renderSectorGateShell('auditor')) return;
    if (!state.explorer) return;
    const { audit_summary, candidates, commitments, audit_chain } = state.explorer;

    const icon = document.getElementById('auditStatusIcon');
    icon.textContent = audit_summary.overall_passed ? '✓' : '!';
    icon.classList.toggle('failed', !audit_summary.overall_passed);

    document.getElementById('auditHeadline').textContent = audit_summary.overall_passed
      ? t('explorer.auditPassedHeadline')
      : 'Integrity Alert Detected';
    document.getElementById('auditMetaLine').textContent =
      `${audit_summary.total_commitments} Commitments • ${audit_summary.total_tallied} Tallied Votes • Audited ${audit_summary.audited_at}`;
    document.getElementById('explorerTipHash').textContent = audit_summary.tip_hash || '—';

    const checksGrid = document.getElementById('auditChecksGrid');
    checksGrid.innerHTML = '';
    const checkTitles = {
      hash_chain_continuity: 'Hash Chain Continuity',
      commitment_reconciliation: 'Commitment-to-Tally Match',
      nullifier_uniqueness: 'Nullifier Uniqueness',
      identity_unlinkability: 'Zero Voter PII Leakage',
    };
    audit_summary.checks.forEach((chk) => {
      const div = document.createElement('div');
      div.className = `audit-check-pill ${chk.passed ? '' : 'fail'}`;
      div.innerHTML = `
        <strong>${chk.passed ? '✓' : '✗'} ${escapeHtml(checkTitles[chk.id] || chk.id)}</strong>
        <span>${escapeHtml(chk.details)}</span>
      `;
      checksGrid.appendChild(div);
    });

    // Privacy-Preserving Vote Tally
    const dyn = (window.VOTECHAIN_DYNAMIC_I18N && window.VOTECHAIN_DYNAMIC_I18N[state.lang]) ||
      window.VOTECHAIN_DYNAMIC_I18N.en;
    const tallyContainer = document.getElementById('explorerTallyBars');
    tallyContainer.innerHTML = '';
    const total = Math.max(audit_summary.total_tallied, 1);
    candidates.forEach((cand) => {
      const count = audit_summary.tally_by_candidate[cand.id] || 0;
      const pct = audit_summary.total_tallied ? Math.round((count / total) * 100) : 0;
      const voteWord = count === 1 ? dyn.voteSingular : dyn.votePlural;
      const row = document.createElement('div');
      row.innerHTML = `
        <div class="tally-row-head">
          <span><strong>${escapeHtml(cand.name)}</strong> <span class="muted">(${escapeHtml(cand.party)})</span></span>
          <span class="mono-line">${count} ${escapeHtml(voteWord)} (${pct}%)</span>
        </div>
        <div class="tally-track">
          <div class="tally-fill" style="width:${pct}%; background:${cand.color}"></div>
        </div>
      `;
      tallyContainer.appendChild(row);
    });

    // Quick commitment chips
    const quickChips = document.getElementById('quickCommitmentChips');
    quickChips.innerHTML = '';
    commitments.slice(0, 5).forEach((c) => {
      const chip = document.createElement('button');
      chip.type = 'button';
      chip.className = 'quick-hash-chip';
      chip.textContent = `Block #${c.block_index}: ${c.commitment_hash.slice(0, 14)}…`;
      chip.addEventListener('click', () => {
        document.getElementById('commitmentSearchInput').value = c.commitment_hash;
        verifyCommitmentHash(c.commitment_hash);
      });
      quickChips.appendChild(chip);
    });

    // Audit chain blocks
    const chainList = document.getElementById('auditChainList');
    chainList.innerHTML = '';
    const filteredBlocks = audit_chain.filter(
      (b) => state.auditFilter === 'ALL' || b.event_type === state.auditFilter
    );
    filteredBlocks.forEach((blk) => {
      const card = document.createElement('div');
      card.className = 'block-card';
      if (
        state.highlightedCommitment &&
        blk.payload?.commitment_hash === state.highlightedCommitment
      ) {
        card.classList.add('highlighted');
      }

      const eventBadgeClass =
        blk.event_type === 'BALLOT_COMMITTED'
          ? 'badge-emerald'
          : blk.event_type === 'DUPLICATE_ATTEMPT_REJECTED'
          ? 'badge-rose'
          : blk.event_type === 'ELECTION_STATE_CHANGED'
          ? 'badge-amber'
          : 'badge-cyan';

      card.innerHTML = `
        <div class="block-head">
          <div>
            <span class="block-index">BLOCK #${blk.index}</span>
            <span class="badge ${eventBadgeClass}">${escapeHtml(blk.event_type)}</span>
          </div>
          <span class="mono-meta">${escapeHtml(blk.timestamp)}</span>
        </div>
        <div class="block-hashes">
          <div>Prev Hash: <code>${escapeHtml(blk.prev_hash)}</code></div>
          <div>Block Hash: <code>${escapeHtml(blk.block_hash)}</code></div>
        </div>
        <pre class="block-payload-pre">${escapeHtml(JSON.stringify(blk.payload, null, 2))}</pre>
      `;
      chainList.appendChild(card);
    });
  }

  async function verifyCommitmentHash(hashVal) {
    const query = (hashVal || '').trim();
    const box = document.getElementById('commitmentVerifyResult');
    if (!query) return;
    try {
      const res = await api(`/api/explorer/verify?commitment=${encodeURIComponent(query)}`);
      state.highlightedCommitment = res.verified ? res.commitment_hash : null;
      box.className = `feedback-box ${res.verified ? 'success' : 'error'}`;
      box.textContent = res.found
        ? `${res.message} (Audit Block #${res.block_index} • Nullifier Prefix: ${res.nullifier_prefix})`
        : res.message;
      box.classList.remove('hidden');
      renderExplorerModule();
    } catch (err) {
      box.className = 'feedback-box error';
      box.textContent = err.message;
      box.classList.remove('hidden');
    }
  }

  async function runServerIntegrityAudit() {
    try {
      const audit = await api('/api/explorer/audit', { method: 'POST', body: {} });
      document.getElementById('tamperSimulationBanner').classList.add('hidden');
      showToast(
        audit.overall_passed
          ? `Server audit passed: ${audit.total_commitments} commitments verified.`
          : 'Audit detected discrepancies!',
        !audit.overall_passed
      );
      await refreshAllData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function simulateTamperDetection() {
    const box = document.getElementById('tamperSimulationBanner');
    try {
      const res = await api('/api/explorer/simulate-tamper', { method: 'POST', body: {} });
      box.className = 'feedback-box error';
      box.innerHTML = `<strong>TAMPER DETECTION PROOF:</strong> ${escapeHtml(res.message)} (Target commitment: <code>${escapeHtml((res.tampered_commitment || '').slice(0, 24))}…</code>)`;
      box.classList.remove('hidden');
    } catch (err) {
      showToast(err.message, true);
    }
  }

  /* ============================================================================
     MODULE 4: SYSTEM ARCHITECTURE
     ============================================================================ */
  function renderArchitectureModule() {
    document.querySelectorAll('.arch-node').forEach((node) => {
      node.classList.toggle('active', Number(node.dataset.stage) === state.activeArchStage);
    });

    const dyn = (window.VOTECHAIN_DYNAMIC_I18N && window.VOTECHAIN_DYNAMIC_I18N[state.lang]) ||
      window.VOTECHAIN_DYNAMIC_I18N.en;
    const stage = (dyn.stages && dyn.stages[state.activeArchStage]) || ARCH_STAGES[state.activeArchStage];
    const inspector = document.getElementById('archStageInspector');
    inspector.innerHTML = `
      <h3>${escapeHtml(stage.title)}</h3>
      <p class="card-sub">${escapeHtml(stage.summary)}</p>
      <div class="arch-inspector-grid">
        <div class="arch-detail-box">
          <span>${escapeHtml(dyn.inputsLabel || 'INPUTS')}</span>
          <div>${escapeHtml(stage.inputs)}</div>
        </div>
        <div class="arch-detail-box">
          <span>${escapeHtml(dyn.outputsLabel || 'OUTPUTS')}</span>
          <div>${escapeHtml(stage.outputs)}</div>
        </div>
        <div class="arch-detail-box">
          <span>${escapeHtml(dyn.statusLabel || 'IMPLEMENTATION STATUS')}</span>
          <div>${escapeHtml(stage.scope)}</div>
        </div>
      </div>
    `;

    if (state.contract) {
      document.getElementById('contractFilePath').textContent = state.contract.file_path;
      document.getElementById('contractCodeBlock').textContent = state.contract.source;
    }
  }

  /* ============================================================================
     MODULE 5: SEAT RESULTS & LIVE MARGIN TRACKER
     ============================================================================ */
  function renderSeatResultsModule() {
    if (!state.seatResults) return;
    const data = state.seatResults;
    const dyn =
      (window.VOTECHAIN_DYNAMIC_I18N && window.VOTECHAIN_DYNAMIC_I18N[state.lang]) ||
      window.VOTECHAIN_DYNAMIC_I18N.en;

    document.getElementById('resultsKpiSeats').textContent = data.total_seats;
    document.getElementById('resultsKpiVotes').textContent = data.total_votes_cast;

    const partyChips = document.getElementById('resultsPartyLeadChips');
    partyChips.innerHTML = '';
    const partyEntries = Object.entries(data.seats_leading_by_party || {});
    if (!partyEntries.length) {
      partyChips.innerHTML = '<span class="muted" style="font-size:0.75rem">No clear leads yet</span>';
    } else {
      partyEntries.forEach(([partyName, count]) => {
        const chip = document.createElement('span');
        chip.className = 'badge badge-cyan';
        const shortName = partyName.split(' ').slice(0, 2).join(' ');
        chip.textContent = `${shortName}: ${count}`;
        partyChips.appendChild(chip);
      });
    }

    const closestEl = document.getElementById('resultsClosestSeatName');
    const closestSub = document.getElementById('resultsClosestSeatMargin');
    if (data.closest_seat) {
      closestEl.textContent = data.closest_seat.seat_name;
      const m = data.closest_seat.lead_margin;
      const vWord = Math.abs(m) === 1 ? dyn.voteSingular : dyn.votePlural;
      closestSub.textContent =
        data.closest_seat.seat_status === 'tied'
          ? `${dyn.tied || 'TIED'} (0 ${vWord})`
          : `+${m} ${vWord} (${data.closest_seat.leader_name})`;
    } else {
      closestEl.textContent = '—';
      closestSub.textContent = '—';
    }

    // Seat Filter Pills
    const filterContainer = document.getElementById('seatFilterPills');
    filterContainer.innerHTML = '';
    const allPill = document.createElement('button');
    allPill.type = 'button';
    allPill.className = `filter-pill ${state.selectedSeatFilter === 'ALL' ? 'active' : ''}`;
    allPill.textContent = `${dyn.allSeats || 'All Seats'} (${data.seats.length})`;
    allPill.addEventListener('click', () => {
      state.selectedSeatFilter = 'ALL';
      renderSeatResultsModule();
    });
    filterContainer.appendChild(allPill);

    data.seats.forEach((seat) => {
      const pill = document.createElement('button');
      pill.type = 'button';
      pill.className = `filter-pill ${state.selectedSeatFilter === seat.seat_code ? 'active' : ''}`;
      pill.textContent = `${seat.seat_code} • ${seat.seat_name}`;
      pill.addEventListener('click', () => {
        state.selectedSeatFilter = seat.seat_code;
        renderSeatResultsModule();
      });
      filterContainer.appendChild(pill);
    });

    // Seat Cards
    const grid = document.getElementById('seatResultsGrid');
    grid.innerHTML = '';
    const visibleSeats = data.seats.filter(
      (s) => state.selectedSeatFilter === 'ALL' || s.seat_code === state.selectedSeatFilter
    );

    visibleSeats.forEach((seat) => {
      const card = document.createElement('div');
      card.className = 'glass-card seat-card';

      const mWord = Math.abs(seat.lead_margin) === 1 ? dyn.voteSingular : dyn.votePlural;
      let seatBadgeHtml = `<span class="badge badge-amber">${escapeHtml(dyn.tied || 'TIED')} (0)</span>`;
      if (seat.seat_status === 'winning' || seat.seat_status === 'won') {
        const sLabel = dyn[seat.seat_status] || seat.seat_status.toUpperCase();
        seatBadgeHtml = `<span class="badge badge-emerald">${escapeHtml(sLabel)}: +${seat.lead_margin} ${escapeHtml(mWord)}</span>`;
      }

      const candRowsHtml = seat.candidates
        .map((c, idx) => {
          const voteWord = c.votes === 1 ? dyn.voteSingular : dyn.votePlural;
          const marginAbs = Math.abs(c.margin);
          const marginWord = marginAbs === 1 ? dyn.voteSingular : dyn.votePlural;
          const statusText = dyn[c.status] || c.status.toUpperCase();

          let badgeClass = 'badge-rose';
          let marginStr = `-${marginAbs} ${marginWord}`;
          let rowHighlight = '';
          if (c.status === 'winning' || c.status === 'won') {
            badgeClass = 'badge-emerald';
            marginStr = `+${c.margin} ${marginWord}`;
            rowHighlight = 'is-winning';
          } else if (c.status === 'tied') {
            badgeClass = 'badge-amber';
            marginStr = `0 ${dyn.votePlural}`;
            rowHighlight = 'is-tied';
          }

          let trendText = `• 0 ${dyn.steadyLabel || 'steady'}`;
          if (c.margin_delta > 0) {
            trendText = `▲ +${c.margin_delta} ${dyn.exceedingLabel || 'exceeding'}`;
          } else if (c.margin_delta < 0) {
            trendText = `▼ ${c.margin_delta} ${dyn.decreasingLabel || 'decreasing'}`;
          }

          const gainStr = c.vote_delta > 0 ? ` (+${c.vote_delta})` : '';

          return `
            <div class="seat-cand-row ${rowHighlight}">
              <div class="seat-cand-top">
                <div class="seat-cand-identity">
                  <span class="seat-rank-pill">#${idx + 1}</span>
                  <span class="seat-color-dot" style="background:${escapeHtml(c.color)}"></span>
                  <div>
                    <div class="seat-cand-name">${escapeHtml(c.name)}</div>
                    <div class="seat-cand-party">${escapeHtml(c.party)}</div>
                  </div>
                </div>
                <div class="seat-margin-cluster">
                  <span class="badge ${badgeClass}">${escapeHtml(statusText)} (${escapeHtml(marginStr)})</span>
                  <span class="margin-trend-line ${escapeHtml(c.trend)}">${escapeHtml(trendText)}</span>
                </div>
              </div>
              <div class="seat-cand-bar-row">
                <div class="tally-track">
                  <div class="tally-fill" style="width:${c.share_pct}%; background:${escapeHtml(c.color)}"></div>
                </div>
                <span class="seat-votes-readout">${c.votes}${escapeHtml(gainStr)} ${escapeHtml(voteWord)} • ${c.share_pct}%</span>
              </div>
            </div>
          `;
        })
        .join('');

      card.innerHTML = `
        <div class="seat-card-header">
          <div>
            <div class="seat-title-row">
              <h2>${escapeHtml(seat.seat_name)}</h2>
              <span class="badge badge-cyan">${escapeHtml(seat.seat_code)}</span>
            </div>
            <div class="seat-meta-line">${escapeHtml(seat.region)} • ${seat.total_votes}/${seat.eligible_voters} ballots (${seat.turnout_percent}% turnout)</div>
          </div>
          ${seatBadgeHtml}
        </div>
        <div class="seat-candidates-list">${candRowsHtml}</div>
      `;
      grid.appendChild(card);
    });
  }

  function escapeHtml(value) {
    return String(value ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  /* ============================================================================
     EVENT WIRING
     ============================================================================ */
  function bindEvents() {
    // Module navigation
    document.querySelectorAll('.nav-item').forEach((item) => {
      item.addEventListener('click', () => switchModule(item.dataset.module));
    });
    document.getElementById('scopeBannerBtn').addEventListener('click', () => {
      switchModule('architecture');
    });

    // Language switcher
    document.querySelectorAll('.lang-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.lang = btn.dataset.lang;
        applyTranslations();
      });
    });

    // Theme toggle
    document.getElementById('themeToggleBtn').addEventListener('click', () => {
      const nextTheme = state.theme === 'dark' ? 'light' : 'dark';
      state.theme = nextTheme;
      if (window.VoteChainCustomizer) {
        window.VoteChainCustomizer.setTheme(nextTheme);
      } else {
        document.documentElement.setAttribute('data-theme', nextTheme);
        document.getElementById('themeIconSun').classList.toggle('hidden', nextTheme === 'dark');
        document.getElementById('themeIconMoon').classList.toggle('hidden', nextTheme === 'light');
      }
    });

    // Step 1 inputs & checks
    ['inputVoterId', 'inputFullName', 'inputDob'].forEach((id) => {
      document.getElementById(id).addEventListener('input', () => {
        renderVirtualIdPreview();
        renderVoterPresets();
      });
    });

    document.getElementById('inputDocUpload').addEventListener('change', (e) => {
      const file = e.target.files[0];
      if (file) {
        document.getElementById('docFileNameLabel').textContent = file.name;
        runSimulatedOcr();
      }
    });

    document.getElementById('runOcrBtn').addEventListener('click', runSimulatedOcr);
    document.getElementById('runLivenessBtn').addEventListener('click', runSimulatedLiveness);
    document.getElementById('tryCameraBtn').addEventListener('click', tryLiveCameraLiveness);
    document.getElementById('manualBlinkBtn')?.addEventListener('click', () => {
      if (!state.voterFlow.cameraStream) {
        showToast('Click Use Camera first to activate webcam for blink verification.', 'error');
        return;
      }
      recordLivenessBlink('camera');
    });
    document.getElementById('retakeCameraBtn')?.addEventListener('click', tryLiveCameraLiveness);
    document.getElementById('stopCameraBtn')?.addEventListener('click', () => {
      stopCameraStream();
      if (!state.voterFlow.livenessVerified) {
        state.voterFlow.livenessBlinkCount = 0;
        updateBlinkDotsUi(0);
        document.getElementById('livenessCameraWrap')?.classList.add('hidden');
        document.getElementById('livenessStage')?.classList.add('hidden');
        updateSimCheckTile('tileLiveness', 'statusLiveness', false, 'detailLiveness', t('voter.livenessDesc'));
      }
    });
    document.getElementById('runGpsBtn').addEventListener('click', runSimulatedGps);
    document.getElementById('testGpsSpoofBtn').addEventListener('click', runOutOfZoneGpsTest);
    document.getElementById('toggleGpsDashboardBtn').addEventListener('click', () => {
      state.gpsDashboardCollapsed = !state.gpsDashboardCollapsed;
      renderAdminGpsDashboard();
    });
    document.getElementById('runAllChecksBtn').addEventListener('click', () => {
      runSimulatedOcr();
      runSimulatedLiveness();
      runSimulatedGps();
    });
    document.getElementById('verifyAgainstMongoBtn').addEventListener('click', verifyEligibilityInMongoDB);
    document.getElementById('resetVoterJourneyBtn').addEventListener('click', resetFullVoterJourney);

    // Step 2
    document.getElementById('backToStep1Btn').addEventListener('click', () => setVoterStep(1));
    document.getElementById('issueCredentialBtn').addEventListener('click', issueAnonymousCredential);
    document.getElementById('proceedToBallotBtn').addEventListener('click', () => setVoterStep(3));

    // Step 3
    document.getElementById('backToStep2Btn').addEventListener('click', () => setVoterStep(2));
    document.getElementById('submitBallotBtn').addEventListener('click', submitMaskedBallot);

    // Step 4
    document.getElementById('verifyInExplorerBtn').addEventListener('click', openReceiptInExplorer);
    document.getElementById('viewSeatResultsFromReceiptBtn').addEventListener('click', () => {
      if (state.voterFlow.receipt?.seat_code) {
        state.selectedSeatFilter = state.voterFlow.receipt.seat_code;
      }
      switchModule('results');
      renderSeatResultsModule();
    });
    document.getElementById('simulateDoubleVoteBtn').addEventListener('click', testDuplicateBallotAttack);
    document.getElementById('printReceiptBtn').addEventListener('click', () => window.print());
    document.getElementById('startNextVoterBtn').addEventListener('click', resetFullVoterJourney);

    // Unified Sector Auth Gates (Admin & Auditor)
    Object.keys(SECTORS).forEach((sector) => {
      const cfg = SECTORS[sector];
      document.getElementById(cfg.mobileInputId).addEventListener('input', () => {
        renderSectorPresetChips(sector);
      });
      document.getElementById(cfg.mobileFormId).addEventListener('submit', (e) => requestSectorOtp(sector, e));
      document.getElementById(cfg.otpFormId).addEventListener('submit', (e) => verifySectorOtp(sector, e));
      document.getElementById(cfg.resendBtnId).addEventListener('click', () => requestSectorOtp(sector));
      document.getElementById(cfg.changeBtnId).addEventListener('click', () => resetSectorOtpStep(sector));
      document.getElementById(cfg.fillBtnId).addEventListener('click', () => {
        const flow = state.sectorAuthFlows[sector];
        if (flow.demoOtp) {
          fillSectorOtpInputs(sector, flow.demoOtp);
        }
      });
      document.getElementById(cfg.logoutBtnId).addEventListener('click', () => logoutSector(sector));

      const otpInputs = getSectorOtpInputs(sector);
      otpInputs.forEach((inp, idx) => {
        inp.addEventListener('input', (e) => {
          const cleaned = e.target.value.replace(/\D/g, '');
          if (cleaned.length > 1) {
            fillSectorOtpInputs(sector, cleaned);
            otpInputs[Math.min(5, cleaned.length - 1)].focus();
            return;
          }
          e.target.value = cleaned;
          if (cleaned && idx < otpInputs.length - 1) {
            otpInputs[idx + 1].focus();
          }
        });
        inp.addEventListener('keydown', (e) => {
          if (e.key === 'Backspace' && !inp.value && idx > 0) {
            otpInputs[idx - 1].focus();
          }
        });
        inp.addEventListener('paste', (e) => {
          e.preventDefault();
          const pasted = (e.clipboardData || window.clipboardData).getData('text');
          fillSectorOtpInputs(sector, pasted);
        });
      });
    });

    // Admin Console Controls
    document.querySelectorAll('.state-btn').forEach((btn) => {
      btn.addEventListener('click', () => setElectionLifecycleState(btn.dataset.state));
    });
    document.getElementById('openRegisterVoterBtn').addEventListener('click', () => {
      document.getElementById('registerVoterDrawer').classList.remove('hidden');
    });
    document.getElementById('closeRegisterVoterBtn').addEventListener('click', () => {
      document.getElementById('registerVoterDrawer').classList.add('hidden');
    });
    document.getElementById('registerVoterDrawer').addEventListener('submit', registerNewVoter);
    document.getElementById('resetDemoDataBtn').addEventListener('click', resetDemoState);

    // Explorer
    document.getElementById('runFullAuditBtn').addEventListener('click', runServerIntegrityAudit);
    document.getElementById('simulateTamperBtn').addEventListener('click', simulateTamperDetection);
    document.getElementById('commitmentLookupForm').addEventListener('submit', (e) => {
      e.preventDefault();
      verifyCommitmentHash(document.getElementById('commitmentSearchInput').value);
    });
    document.querySelectorAll('.filter-pill').forEach((pill) => {
      pill.addEventListener('click', () => {
        state.auditFilter = pill.dataset.filter;
        document.querySelectorAll('.filter-pill').forEach((p) =>
          p.classList.toggle('active', p === pill)
        );
        renderExplorerModule();
      });
    });

    // Architecture
    document.querySelectorAll('.arch-node').forEach((node) => {
      node.addEventListener('click', () => {
        state.activeArchStage = Number(node.dataset.stage);
        renderArchitectureModule();
      });
    });
    document.getElementById('copyContractBtn').addEventListener('click', async () => {
      if (!state.contract) return;
      try {
        await navigator.clipboard.writeText(state.contract.source);
        showToast('Aleph Zero ink! stub copied to clipboard.');
      } catch {
        showToast('Unable to copy automatically — select code manually.', true);
      }
    });

    // Seat Results Refresh
    document.getElementById('refreshSeatResultsBtn').addEventListener('click', async () => {
      await refreshAllData();
      showToast('Live seat standings & margins refreshed.');
    });
  }

  function openReceiptInExplorer() {
    if (!state.voterFlow.receipt) return false;
    const hash = state.voterFlow.receipt.commitment_hash;
    switchModule('explorer');
    document.getElementById('commitmentSearchInput').value = hash;
    if (state.sectorSessions.auditor?.session_token) {
      verifyCommitmentHash(hash);
    } else {
      state.pendingExplorerCommitment = hash;
      showToast('Log in to Auditor Explorer with a registered mobile + OTP to verify this receipt.');
    }
    return true;
  }

  function findMatchedVoterFromInputs() {
    const rawId = document.getElementById('inputVoterId')?.value.trim().toUpperCase() || '';
    const normId = rawId.replace(/[^A-Z0-9]/g, '');
    const rawName = document.getElementById('inputFullName')?.value.trim().toLowerCase() || '';
    return (
      state.voters.find((v) => v.voter_id.toUpperCase() === rawId) ||
      (normId
        ? state.voters.find(
            (v) => v.voter_id.toUpperCase().replace(/[^A-Z0-9]/g, '') === normId
          )
        : null) ||
      (rawName
        ? state.voters.find((v) => v.full_name.toLowerCase() === rawName)
        : null)
    );
  }

  async function executeHelpDeskAction(actionId) {
    switch (actionId) {
      case 'run_diagnostics': {
        return { ok: true, message: 'Live session telemetry scanned.' };
      }
      case 'fix_voter_id_format': {
        const matched = findMatchedVoterFromInputs();
        if (!matched) {
          return { ok: false, message: 'No registered voter matched that ID formatting.' };
        }
        document.getElementById('inputVoterId').value = matched.voter_id;
        renderVirtualIdPreview();
        renderVoterPresets();
        document.getElementById('step1Feedback')?.classList.add('hidden');
        return {
          ok: true,
          params: { voter_id: matched.voter_id },
          message: `Formatted UniqueID Number to ${matched.voter_id}.`,
        };
      }
      case 'sync_profile_fields': {
        const matched = findMatchedVoterFromInputs();
        if (!matched) {
          return { ok: false, message: 'Enter or select a registered UniqueID Number first so MongoDB fields can sync.' };
        }
        document.getElementById('inputVoterId').value = matched.voter_id;
        document.getElementById('inputFullName').value = matched.full_name;
        document.getElementById('inputDob').value = matched.dob;
        renderVirtualIdPreview();
        renderVoterPresets();
        document.getElementById('step1Feedback')?.classList.add('hidden');
        runSimulatedOcr();
        await new Promise((r) => setTimeout(r, 700));
        return {
          ok: true,
          params: { name: matched.full_name, voter_id: matched.voter_id },
          message: `Synced ${matched.full_name} (${matched.voter_id}) from MongoDB & completed OCR.`,
        };
      }
      case 'run_missing_checks': {
        switchModule('voter');
        setVoterStep(1);
        document.getElementById('step1Feedback')?.classList.add('hidden');
        if (!state.voterFlow.gpsVerified) runSimulatedGps();
        if (!state.voterFlow.ocrVerified) {
          runSimulatedOcr();
        }
        if (!state.voterFlow.livenessVerified) {
          await runSimulatedLiveness();
        } else if (!state.voterFlow.ocrVerified) {
          await new Promise((r) => setTimeout(r, 700));
        }
        return { ok: true, message: 'Completed all pending Step 1 checks (OCR, 2-blink Liveness, GPS).' };
      }
      case 'use_sandbox_liveness': {
        switchModule('voter');
        setVoterStep(1);
        await runSimulatedLiveness();
        document.getElementById('step1Feedback')?.classList.add('hidden');
        return { ok: true, message: 'Completed simulated 2-blink biometric liveness check without requiring webcam permissions.' };
      }
      case 'recalibrate_gps': {
        switchModule('voter');
        setVoterStep(1);
        runSimulatedGps();
        document.getElementById('step1Feedback')?.classList.add('hidden');
        return { ok: true, message: 'GPS geofence coordinates locked back inside your authorized constituency.' };
      }
      case 'verify_and_proceed': {
        switchModule('voter');
        await verifyEligibilityInMongoDB();
        if (state.voterFlow.verifiedVoter) {
          return {
            ok: true,
            params: { name: state.voterFlow.verifiedVoter.full_name },
            message: `Verified ${state.voterFlow.verifiedVoter.full_name} against MongoDB.`,
          };
        }
        return {
          ok: false,
          message: document.getElementById('step1Feedback')?.textContent || 'Eligibility checks still require fixes.',
        };
      }
      case 'regenerate_salt': {
        state.voterFlow.blindingSalt = generateHexSalt(16);
        const saltEl = document.getElementById('previewBlindingSalt');
        if (saltEl) saltEl.textContent = state.voterFlow.blindingSalt;
        if (state.voterFlow.selectedChoiceId) {
          const digest = await sha256Hex(
            `MASKED_CHOICE|${state.voterFlow.selectedChoiceId}|${state.voterFlow.blindingSalt}`
          );
          const digestEl = document.getElementById('previewMaskedDigest');
          if (digestEl) digestEl.textContent = digest;
        }
        return { ok: true, message: 'Generated a fresh 128-bit random blinding salt for ballot privacy.' };
      }
      case 'jump_to_step3': {
        if (!state.voterFlow.credential) {
          return { ok: false, message: 'Generate your Step 2 anonymous credential first.' };
        }
        switchModule('voter');
        setVoterStep(3);
        return { ok: true, message: 'Opened Step 3 (Select Candidate & Mask Ballot).' };
      }
      case 'switch_eligible_profile': {
        const curId = document.getElementById('inputVoterId')?.value.trim().toUpperCase() || '';
        const candidate =
          state.voters.find((v) => v.eligible && !v.credential_issued && v.voter_id.toUpperCase() !== curId) ||
          state.voters.find((v) => v.eligible && !v.credential_issued);
        if (!candidate) {
          return { ok: false, message: 'All seeded profiles have already voted. Ask Admin to reset demo or register a new voter.' };
        }
        switchModule('voter');
        resetFullVoterJourney();
        document.getElementById('inputVoterId').value = candidate.voter_id;
        document.getElementById('inputFullName').value = candidate.full_name;
        document.getElementById('inputDob').value = candidate.dob;
        renderVoterPresets();
        renderVirtualIdPreview();
        return {
          ok: true,
          params: {
            name: candidate.full_name,
            voter_id: candidate.voter_id,
            seat: candidate.constituency_code,
          },
          message: `Loaded eligible voter profile: ${candidate.full_name} (${candidate.voter_id}, ${candidate.constituency_code}).`,
        };
      }
      case 'reset_voter_session': {
        switchModule('voter');
        resetFullVoterJourney();
        return { ok: true, message: 'Voter session reset cleanly to Step 1.' };
      }
      case 'verify_receipt_explorer': {
        if (!openReceiptInExplorer()) {
          return { ok: false, message: 'No receipt in this session yet—cast a ballot in Step 3 first.' };
        }
        return { ok: true, message: 'Opened Module 03 (Auditor Explorer) with your receipt commitment hash.' };
      }
      case 'view_seat_results': {
        switchModule('results');
        renderSeatResultsModule();
        return { ok: true, message: 'Opened Module 05 (Seat Results & Live Margins).' };
      }
      case 'enable_readable_mode': {
        if (window.VoteChainCustomizer) {
          window.VoteChainCustomizer.setReadableMode();
        } else {
          document.documentElement.setAttribute('data-density', 'spacious');
        }
        return { ok: true, message: 'Enabled High-Readability Spacious layout.' };
      }
      case 'open_customizer_text': {
        document.getElementById('openCustomizerBtn')?.click();
        return { ok: true, message: 'Opened UI & Text Customizer Studio.' };
      }
      default:
        return { ok: false, message: `Unsupported Help Desk action: ${actionId}` };
    }
  }

  async function init() {
    bindEvents();
    window.VoteChainCustomizer?.init({
      getLang: () => state.lang,
      onThemeSync: (theme) => {
        state.theme = theme;
        document.getElementById('themeIconSun')?.classList.toggle('hidden', theme === 'dark');
        document.getElementById('themeIconMoon')?.classList.toggle('hidden', theme === 'light');
      },
      onRefreshText: () => applyTranslations(),
      onToast: (msg, isError) => showToast(msg, isError),
    });
    window.VoteChainHelpDesk?.init({
      getContext: () => ({
        step: state.voterFlow.step,
        election_state: state.overview?.election?.state || 'active',
        voter_id: document.getElementById('inputVoterId')?.value.trim() || '',
        full_name: document.getElementById('inputFullName')?.value.trim() || '',
        dob: document.getElementById('inputDob')?.value.trim() || '',
        ocr_verified: state.voterFlow.ocrVerified,
        liveness_verified: state.voterFlow.livenessVerified,
        gps_verified: state.voterFlow.gpsVerified,
        geo_coords: state.voterFlow.geoCoords,
        has_credential: Boolean(state.voterFlow.credential),
        has_receipt: Boolean(state.voterFlow.receipt),
        selected_choice_id: state.voterFlow.selectedChoiceId || '',
      }),
      executeAction: executeHelpDeskAction,
      translate: (key) => t(key),
      onToast: (msg, isError) => showToast(msg, isError),
    });
    applyTranslations();
    try {
      await refreshAllData();
    } catch (err) {
      showToast(`Failed to connect to backend API: ${err.message}`, true);
    }
  }

  document.addEventListener('DOMContentLoaded', init);
})();

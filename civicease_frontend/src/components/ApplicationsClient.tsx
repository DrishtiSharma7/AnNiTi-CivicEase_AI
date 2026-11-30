'use client';

import React, { useState, useEffect, useCallback } from 'react';
import Link from 'next/link';
import { Sidebar } from '@/components/Sidebar';
import { AppHeader } from '@/components/AppHeader';
import { usePersona } from '@/context/PersonaContext';
import { api, ApplicationItem, API_BASE_URL } from '@/lib/api';

export function ApplicationsClient() {
  const { activePersona, personaId, isAuthenticated, loginDemoPersona, language, showToast } = usePersona();
  const [liveApps, setLiveApps] = useState<ApplicationItem[]>([]);
  const [busyAppId, setBusyAppId] = useState<string | null>(null);

  const loadApps = useCallback(async () => {
    if (!isAuthenticated) {
      setLiveApps([]);
      return;
    }
    try {
      const list = await api.listApplications();
      setLiveApps(list);
    } catch {
      setLiveApps([]);
    }
  }, [isAuthenticated]);

  useEffect(() => {
    loadApps();
  }, [loadApps, personaId]);

  const runAction = async (appId: string, label: string, fn: () => Promise<any>) => {
    setBusyAppId(appId);
    try {
      await fn();
      await loadApps();
      showToast(label);
    } catch (err: any) {
      showToast(err?.message || 'Action failed.');
    } finally {
      setBusyAppId(null);
    }
  };

  const handleGate5Submit = (appId: string) =>
    runAction(appId, 'Gate 5 complete: Signed approval token verified & application submitted!', async () => {
      const tok = await api.getApprovalToken(appId);
      await api.submitApplication(appId, tok.approval_token);
    });

  const [applications, setApplications] = useState([
    {
      id: 'APP-MOHUA-2026-9921',
      scheme: "PM Street Vendor's AtmaNirbhar Nidhi (PM SVANidhi)",
      portal: 'pmsvanidhi.mohua.gov.in',
      date: '16 Nov 2026',
      amount: '₹10,000 (1st Tranche)',
      status: 'Awaiting Human Gate',
      statusColor: 'bg-purple-100 text-purple-800 border-purple-200',
      action: 'Biometric Sign-Off Required',
      progress: 85,
    },
    {
      id: 'APP-MAHA-DBT-88219',
      scheme: 'Post-Matric Scholarship Scheme',
      portal: 'mahadbt.maharashtra.gov.in',
      date: '10 Nov 2026',
      amount: '₹13,500 / Year',
      status: 'Submitted to State Portal',
      statusColor: 'bg-emerald-100 text-emerald-800 border-emerald-200',
      action: 'Under Scrutiny by Welfare Officer',
      progress: 60,
    },
  ]);

  const handleSignOff = (appId: string) => {
    showToast('Citizen OTP Sign-Off Complete. Application submitted to official portal!');
    setApplications((prev) =>
      prev.map((app) =>
        app.id === appId
          ? {
              ...app,
              status: 'Direct Benefit Transfer (DBT) In Flight',
              statusColor: 'bg-emerald-100 text-emerald-800 border-emerald-200',
              action: 'Disbursement Scheduled to Bank Account',
              progress: 95,
            }
          : app
      )
    );
  };

  return (
    <div className="min-h-screen bg-background text-on-surface flex">
      <Sidebar />

      <div className="lg:pl-64 pl-0 flex-1 flex flex-col min-h-screen w-full">
        <AppHeader />

        <main className="pt-20 px-4 sm:px-6 lg:px-8 pb-12 flex-1 max-w-7xl w-full mx-auto space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h1 className="font-heading font-extrabold text-xl sm:text-2xl text-primary">
                {language === 'hi' ? 'नागरिक कल्याण आवेदन ट्रैकिंग' : 'Citizen Welfare Applications Tracking'}
              </h1>
              <p className="text-xs text-on-surface-variant mt-1">
                {language === 'hi'
                  ? `${activePersona.nameHi} के लिए 5 मानवीय गेट्स और रियल-टाइम DBT ट्रैकिंग`
                  : `Real-time DBT milestones & statutory non-hallucinatory tracking for ${activePersona.name}`}
              </p>
            </div>
            <Link
              href="/schemes"
              className="px-4 py-2 rounded-xl bg-primary text-white text-xs font-bold shadow-sm hover:bg-primary-container self-start sm:self-auto"
            >
              + New Application
            </Link>
          </div>

          {/* Live Backend Applications & Five Human Gates */}
          <div className="p-5 rounded-2xl bg-surface-container-lowest border border-surface-container-high shadow-sm space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <h2 className="font-heading font-bold text-sm text-primary flex items-center gap-2">
                  <span className="material-symbols-outlined text-secondary text-lg">security</span>
                  Five Human Gates Workflow (Live FastAPI Backend)
                </h2>
                <p className="text-[11px] text-on-surface-variant">
                  1 Profile Consent → 2 Doc Consent → 3 Approve Readiness → 4 Login/OTP/CAPTCHA → 5 Signed Final Submit
                </p>
              </div>
              {!isAuthenticated && (
                <button
                  type="button"
                  onClick={() => loginDemoPersona(personaId)}
                  className="px-3 py-1.5 rounded-lg bg-secondary text-white text-xs font-bold"
                >
                  Connect Backend Session
                </button>
              )}
            </div>

            {liveApps.length === 0 ? (
              <div className="p-4 rounded-xl bg-surface-container-low text-xs text-on-surface-variant flex items-center justify-between">
                <span>No live backend applications yet. Pick a scheme on the Schemes page to start one.</span>
                <Link href="/schemes" className="px-3 py-1.5 rounded-lg bg-primary text-white font-bold">
                  Browse Schemes
                </Link>
              </div>
            ) : (
              <div className="space-y-4">
                {liveApps.map((app) => (
                  <div key={app.id} className="p-4 rounded-xl bg-surface-container-low border border-surface-container-high space-y-3 text-xs">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div>
                        <span className="font-mono text-[10px] text-outline block">ID: {app.id}</span>
                        <span className="font-bold text-sm text-primary">Scheme: {app.scheme_id}</span>
                      </div>
                      <span className="px-2.5 py-1 rounded-full bg-white border border-surface-container-high font-mono font-bold text-[11px] uppercase text-secondary">
                        Status: {app.status}
                      </span>
                    </div>

                    {/* 5 Human Gates Badges */}
                    <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
                      {[
                        { label: 'Gate 1: Profile', ok: app.gates['1_profile_consent'] },
                        { label: 'Gate 2: Docs', ok: app.gates['2_document_consent'] },
                        { label: 'Gate 3: Report', ok: app.gates['3_readiness_approved'] },
                        { label: 'Gate 4: OTP/CAPTCHA', ok: app.gates['4_login_otp_captcha_done_by_citizen'] },
                        { label: 'Gate 5: Submit', ok: app.gates['5_final_submit_by_citizen'] },
                      ].map((g) => (
                        <div
                          key={g.label}
                          className={`p-2 rounded-lg border text-center font-bold text-[10px] ${
                            g.ok
                              ? 'bg-emerald-50 border-emerald-300 text-emerald-800'
                              : 'bg-white border-surface-container-high text-on-surface-variant'
                          }`}
                        >
                          {g.label} {g.ok ? '✓' : '○'}
                        </div>
                      ))}
                    </div>

                    {/* Readiness Summary if computed */}
                    {app.readiness && (
                      <div className="p-3 rounded-lg bg-white border border-surface-container-high space-y-1.5">
                        <div className="flex items-center gap-3 font-bold">
                          <span className="text-red-700">Red (Blocking): {app.readiness.blocking.length}</span>
                          <span className="text-amber-700">Amber (Warning): {app.readiness.warning.length}</span>
                          <span className="text-emerald-700">Green (Passed): {app.readiness.passed.length}</span>
                          <span className="ml-auto font-mono text-[10px] text-outline">
                            Ready: {app.readiness.ready ? 'YES' : 'NO'}
                          </span>
                        </div>
                        {app.readiness.blocking.map((b, i) => (
                          <div key={i} className="text-[11px] text-red-700">
                            • [{b.code}] {b.message} — Fix: {b.fix}
                          </div>
                        ))}
                      </div>
                    )}

                    {/* Action Buttons */}
                    <div className="flex flex-wrap gap-2 pt-1">
                      <button
                        type="button"
                        disabled={busyAppId === app.id}
                        onClick={() => runAction(app.id, 'Readiness report computed!', () => api.computeReadiness(app.id))}
                        className="px-3 py-1.5 rounded-lg bg-white border border-surface-container-high font-bold text-primary hover:bg-surface-container"
                      >
                        1. Compute Readiness
                      </button>
                      <button
                        type="button"
                        disabled={busyAppId === app.id || !app.readiness?.ready}
                        onClick={() => runAction(app.id, 'Gate 3 approved!', () => api.approveGate3(app.id))}
                        className="px-3 py-1.5 rounded-lg bg-white border border-surface-container-high font-bold text-primary hover:bg-surface-container disabled:opacity-40"
                      >
                        2. Approve Gate 3
                      </button>
                      <button
                        type="button"
                        disabled={busyAppId === app.id || !app.gates['3_readiness_approved']}
                        onClick={() =>
                          runAction(app.id, 'Form prepared & pre-filled!', async () => {
                            await api.prepareApplication(app.id);
                            await api.prefillApplication(app.id);
                          })
                        }
                        className="px-3 py-1.5 rounded-lg bg-white border border-surface-container-high font-bold text-primary hover:bg-surface-container disabled:opacity-40"
                      >
                        3. Prepare & Prefill
                      </button>
                      <button
                        type="button"
                        disabled={busyAppId === app.id || !app.form_hash}
                        onClick={() => runAction(app.id, 'Gate 4 (Login/OTP/CAPTCHA) marked complete!', () => api.completeGate4(app.id))}
                        className="px-3 py-1.5 rounded-lg bg-white border border-surface-container-high font-bold text-primary hover:bg-surface-container disabled:opacity-40"
                      >
                        4. Complete Gate 4
                      </button>
                      <button
                        type="button"
                        disabled={busyAppId === app.id || !app.gates['4_login_otp_captcha_done_by_citizen'] || app.gates['5_final_submit_by_citizen']}
                        onClick={() => handleGate5Submit(app.id)}
                        className="px-3 py-1.5 rounded-lg bg-secondary text-white font-bold hover:opacity-90 disabled:opacity-40"
                      >
                        5. Sign & Final Submit (Gate 5)
                      </button>
                      <a
                        href={`${API_BASE_URL}/applications/${app.id}/checklist.pdf`}
                        target="_blank"
                        rel="noreferrer"
                        className="px-3 py-1.5 rounded-lg bg-surface-container text-primary font-bold ml-auto"
                      >
                        Checklist PDF
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="space-y-4">
            {applications.map((app) => (
              <div
                key={app.id}
                className="p-5 sm:p-6 rounded-2xl bg-surface-container-lowest border border-surface-container-high shadow-sm space-y-4"
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3">
                  <div>
                    <span className="font-mono text-[10px] text-outline font-bold block">{app.id}</span>
                    <h2 className="font-heading font-bold text-base text-primary mt-0.5">{app.scheme}</h2>
                    <span className="text-xs text-on-surface-variant font-mono">Official Portal: {app.portal}</span>
                  </div>
                  <span
                    className={`px-3 py-1 rounded-full text-xs font-bold border ${app.statusColor} self-start`}
                  >
                    {app.status}
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 p-3.5 rounded-xl bg-surface-container-low text-xs border border-surface-container-high">
                  <div>
                    <span className="text-outline text-[10px] uppercase block">Grant / Sanction</span>
                    <span className="font-bold text-secondary text-sm">{app.amount}</span>
                  </div>
                  <div>
                    <span className="text-outline text-[10px] uppercase block">Filing Timestamp</span>
                    <span className="font-bold text-primary">{app.date}</span>
                  </div>
                  <div>
                    <span className="text-outline text-[10px] uppercase block">Current Next Step</span>
                    <span className="font-bold text-purple-700">{app.action}</span>
                  </div>
                </div>

                <div className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-on-surface-variant font-medium">Application Completion Progress</span>
                    <span className="font-mono font-bold text-secondary">{app.progress}%</span>
                  </div>
                  <div className="w-full bg-surface-container-high h-2 rounded-full overflow-hidden">
                    <div
                      className="bg-secondary h-full rounded-full transition-all duration-700"
                      style={{ width: `${app.progress}%` }}
                    ></div>
                  </div>
                </div>

                <div className="flex flex-col sm:flex-row sm:items-center justify-between pt-2 border-t border-surface-container-high text-xs gap-3">
                  <span className="text-outline text-[11px] font-mono">
                    Cryptographic Attestation Hash: 9f8a...34e1
                  </span>
                  {app.progress < 90 ? (
                    <button
                      type="button"
                      onClick={() => handleSignOff(app.id)}
                      className="px-4 py-2 rounded-xl bg-purple-700 hover:bg-purple-800 text-white font-bold text-xs flex items-center justify-center gap-1.5 shadow-sm transition-colors self-start sm:self-auto"
                    >
                      <span className="material-symbols-outlined text-sm">fingerprint</span>
                      <span>Sign-Off via Citizen OTP</span>
                    </button>
                  ) : (
                    <span className="text-secondary font-bold flex items-center gap-1 text-xs">
                      <span className="material-symbols-outlined text-sm">check_circle</span>
                      <span>Authorized by Citizen</span>
                    </span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </main>
      </div>
    </div>
  );
}

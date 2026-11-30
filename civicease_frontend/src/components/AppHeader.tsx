'use client';

import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { usePersona } from '@/context/PersonaContext';
import { api } from '@/lib/api';

export const AppHeader = () => {
  const { activePersona, personaId, togglePersona, isAuthenticated, language, toggleLanguage, toggleMobileSidebar } =
    usePersona();
  const [isNotifOpen, setIsNotifOpen] = useState(false);
  const [reminders, setReminders] = useState<Array<{ title: string; detail: string; href: string }>>([]);

  useEffect(() => {
    const fallback =
      language === 'hi'
        ? [
            {
              title: activePersona.status === 'clean' ? 'आय प्रमाणपत्र 18 दिनों में समाप्त होगा' : 'नाम मिलान त्रुटि (#AUD-7729)',
              detail: activePersona.status === 'clean' ? 'PMAY-U 2.0 के लिए नवीनीकरण आवश्यक है' : 'Ramesh Kr. बनाम Ramesh Kumar सुधारें',
              href: '/documents/audit',
            },
            {
              title: 'PM SVANidhi दस्तावेज़ तैयार हैं',
              detail: 'आवेदन जमा करने के लिए Gate 3-5 पूरा करें',
              href: '/applications',
            },
            {
              title: 'राष्ट्रीय छात्रवृत्ति समय-सीमा',
              detail: 'आवेदन की अंतिम तिथि निकट है',
              href: '/schemes',
            },
          ]
        : [
            {
              title: activePersona.status === 'clean' ? 'Income Certificate expiring in 18 days' : 'Name Mismatch Alert (#AUD-7729)',
              detail: activePersona.status === 'clean' ? 'Renewal needed for PMAY-U 2.0' : 'Fix Ramesh Kr. vs Ramesh Kumar',
              href: '/documents/audit',
            },
            {
              title: 'PM SVANidhi dossier ready',
              detail: 'Complete Human Gates 3-5 to submit',
              href: '/applications',
            },
            {
              title: 'National Scholarship deadline',
              detail: 'Check eligibility & apply on NSP',
              href: '/schemes',
            },
          ];

    if (!isAuthenticated) {
      setReminders(fallback);
      return;
    }
    api
      .notifications()
      .then((res) => {
        const list = (res?.reminders || []).map((r: any) => ({
          title: r.message || r.title || r.code || 'Alert',
          detail: r.due || r.detail || res.next_deadline || '',
          href: r.doc_id ? '/documents/audit' : '/applications',
        }));
        setReminders(list.length > 0 ? list : fallback);
      })
      .catch(() => setReminders(fallback));
  }, [isAuthenticated, language, activePersona.status, personaId]);

  return (
    <header className="fixed top-0 left-0 lg:left-64 right-0 h-16 bg-surface-container-lowest/95 backdrop-blur-md shadow-[0_1px_8px_rgba(20,43,74,0.04)] border-b border-surface-container-high/60 z-30 flex items-center justify-between px-4 sm:px-6 lg:px-8">
      {/* Left: Mobile Hamburger Toggle + Search */}
      <div className="flex items-center gap-3 flex-1 max-w-xl">
        <button
          onClick={toggleMobileSidebar}
          className="lg:hidden p-2 rounded-xl text-primary hover:bg-surface-container transition-colors flex items-center justify-center"
          aria-label="Open navigation menu"
        >
          <span className="material-symbols-outlined text-2xl">menu</span>
        </button>

        <div className="relative flex items-center w-full">
          <span className="material-symbols-outlined absolute left-3 text-outline text-lg">search</span>
          <input
            type="search"
            placeholder={
              language === 'en'
                ? 'Search schemes, documents, subsidies...'
                : 'योजनाएं, दस्तावेज़, सब्सिडी खोजें...'
            }
            className="w-full h-10 pl-10 pr-4 bg-surface-container-low rounded-xl text-xs text-on-surface placeholder:text-outline focus:outline-none focus:bg-surface-container-lowest focus:ring-1 focus:ring-secondary transition-all border border-transparent focus:border-secondary/30"
          />
        </div>
      </div>

      {/* Right Controls */}
      <div className="flex items-center gap-2 sm:gap-3 ml-3 sm:ml-6">
        {/* Persona Quick Toggle Badge */}
        <button
          onClick={togglePersona}
          className="flex items-center gap-1.5 px-2.5 sm:px-3 py-1.5 rounded-xl border border-secondary/30 bg-secondary-container/20 hover:bg-secondary-container/40 text-on-secondary-container text-xs transition-colors"
          title="Click to toggle between Asha Sharma (Clean) and Ramesh Kumar (Broken)"
        >
          <span className="material-symbols-outlined text-sm text-secondary">tune</span>
          <span className="font-semibold hidden sm:inline">
            Persona: <span className="underline">{activePersona.name}</span>
          </span>
          <span className="font-bold sm:hidden">{activePersona.name.split(' ')[0]}</span>
        </button>

        {/* Language Switcher */}
        <div className="flex items-center bg-surface-container-low p-0.5 sm:p-1 rounded-lg text-xs font-semibold">
          <button
            onClick={() => language !== 'en' && toggleLanguage()}
            className={`px-2 sm:px-2.5 py-1 rounded transition-colors ${
              language === 'en'
                ? 'bg-surface-container-lowest text-primary font-bold shadow-sm'
                : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            EN
          </button>
          <button
            onClick={() => language !== 'hi' && toggleLanguage()}
            className={`px-2 sm:px-2.5 py-1 rounded transition-colors ${
              language === 'hi'
                ? 'bg-surface-container-lowest text-primary font-bold shadow-sm'
                : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            हिं
          </button>
        </div>

        {/* Notifications dropdown */}
        <div className="relative">
          <button
            type="button"
            onClick={() => setIsNotifOpen((prev) => !prev)}
            aria-label="Notifications"
            className="relative p-2 text-on-surface-variant hover:text-on-surface hover:bg-surface-container-low rounded-xl transition-colors"
          >
            <span className="material-symbols-outlined text-xl">notifications</span>
            <span className="absolute top-1.5 right-1.5 w-4 h-4 bg-error text-white rounded-full flex items-center justify-center text-[10px] font-bold">
              {reminders.length}
            </span>
          </button>

          {isNotifOpen && (
            <div className="absolute right-0 mt-2 w-80 bg-surface-container-lowest rounded-2xl border border-surface-container-high shadow-2xl p-3 space-y-2 z-50">
              <div className="flex items-center justify-between px-1 pb-1.5 border-b border-surface-container-high">
                <span className="text-xs font-bold text-primary">
                  {language === 'hi' ? `सूचनाएँ (${reminders.length})` : `Notifications (${reminders.length})`}
                </span>
                <button
                  type="button"
                  onClick={() => setIsNotifOpen(false)}
                  className="text-[11px] font-bold text-outline hover:text-primary"
                >
                  ✕
                </button>
              </div>
              <div className="space-y-1.5 max-h-72 overflow-y-auto">
                {reminders.map((item, idx) => (
                  <Link
                    key={idx}
                    href={item.href}
                    onClick={() => setIsNotifOpen(false)}
                    className="block p-2.5 rounded-xl bg-surface-container-low hover:bg-surface-container transition-colors"
                  >
                    <div className="text-xs font-bold text-primary">{item.title}</div>
                    {item.detail && <div className="text-[11px] text-on-surface-variant mt-0.5">{item.detail}</div>}
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="h-6 w-px bg-surface-container-high hidden sm:block"></div>

        {/* Citizen Profile Avatar */}
        <Link href="/settings" className="flex items-center gap-2 pl-1 hover:opacity-90 transition-opacity">
          <div className="w-8 h-8 rounded-full overflow-hidden bg-primary-container text-secondary-fixed flex items-center justify-center font-bold text-xs border border-secondary-fixed/30 shadow-sm">
            {activePersona.name
              .split(' ')
              .map((n) => n[0])
              .join('')}
          </div>
          <div className="hidden md:flex flex-col text-left">
            <span className="text-xs text-on-surface leading-tight font-bold">
              {language === 'en' ? activePersona.name : activePersona.nameHi}
            </span>
            <span className="text-[10px] text-secondary font-semibold leading-none">
              {language === 'hi'
                ? activePersona.status === 'clean'
                  ? 'सत्यापित नागरिक'
                  : 'सुधार लंबित'
                : activePersona.status === 'clean'
                ? 'Verified Citizen'
                : 'Discrepancy Pending'}
            </span>
          </div>
        </Link>
      </div>
    </header>
  );
};

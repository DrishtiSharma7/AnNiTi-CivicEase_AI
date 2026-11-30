'use client';

import React, { useState, useEffect, useRef, Suspense } from 'react';
import Link from 'next/link';
import { useSearchParams } from 'next/navigation';
import { Sidebar } from '@/components/Sidebar';
import { AppHeader } from '@/components/AppHeader';
import { usePersona } from '@/context/PersonaContext';
import { api, ReadinessReport, SchemeCard } from '@/lib/api';

interface NextQuestion {
  field: string;
  question: string;
  why: string;
  language: string;
  type: string;
  quick_replies?: string[];
  optional?: boolean;
}

interface Message {
  id: string;
  sender: 'ai' | 'user';
  text: string;
  time: string;
  structuredCard?: boolean;
  agent?: string;
  humanGate?: number | null;
  fromTrainedDb?: boolean;
  nextQuestion?: NextQuestion;
  schemes?: SchemeCard[];
  readiness?: ReadinessReport;
  prefillFields?: Record<string, any>;
  trackingItems?: Array<{ id: string; scheme_id: string; status: string }>;
  reminders?: Array<{ message?: string; title?: string; due?: string }>;
}

const SILENCE_WAIT_MS = 3000;

function detectMessageLanguage(text: string, fallback: 'en' | 'hi'): 'en' | 'hi' {
  if (/[\u0900-\u097F]/.test(text)) return 'hi';
  const low = text.toLowerCase();
  const hiWords = ['kaise', 'kese', 'kya', 'muje', 'mujhe', 'chaiye', 'chiye', 'bnwana', 'banwana', 'yojana', 'vidhwa', 'konse', 'kaunse', 'btao', 'batao', 'haryana me', 'rajasthan me'];
  if (hiWords.some((w) => low.includes(w))) return 'hi';
  if (/^[a-z0-9\s.,?!'"-]+$/i.test(text.trim())) return 'en';
  return fallback;
}

function AssistantContent() {
  const searchParams = useSearchParams();
  const initialQuery = searchParams.get('q');

  const { activePersona, personaId, language, setLanguage, isAuthenticated, loginDemoPersona, grantConsent, showToast } = usePersona();

  const [ttsActive, setTtsActive] = useState(true);
  const [inputText, setInputText] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const [voiceWaiting3s, setVoiceWaiting3s] = useState(false);
  const [mobileTab, setMobileTab] = useState<'chat' | 'profile' | 'history'>('chat');
  const chatBottomRef = useRef<HTMLDivElement>(null);
  const activeAudioRef = useRef<HTMLAudioElement | null>(null);
  const silenceTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const recognitionRef = useRef<any>(null);

  const stopAiSpeech = () => {
    if (silenceTimerRef.current) {
      clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }
    setVoiceWaiting3s(false);
    if (activeAudioRef.current) {
      activeAudioRef.current.pause();
      activeAudioRef.current.currentTime = 0;
      activeAudioRef.current = null;
    }
    if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  };

  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      sender: 'ai',
      text: `Namaste ${activePersona.name}! I am your CivicEase AI Copilot. I have synchronized your sovereign vault data (${activePersona.domicile}, ${activePersona.category}). How can I assist with welfare schemes, document audits, or eligibility cross-checks today?`,
      time: '10:42 AM',
    },
    {
      id: '2',
      sender: 'user',
      text: 'Can I apply for the PM SVANidhi scheme with my current documents? What documents are missing?',
      time: '10:43 AM',
    },
    {
      id: '3',
      sender: 'ai',
      text: 'I have audited your sovereign credentials against the latest Ministry of Housing & Urban Affairs (MoHUA) Gazette notification. Here is your deterministic readiness breakdown:',
      time: '10:43 AM',
      structuredCard: true,
    },
  ]);

  const playTts = async (text: string, speakLang: 'en' | 'hi' = language, forceSpeak = false) => {
    if (!ttsActive && !forceSpeak) return;
    stopAiSpeech();
    try {
      const blob = await api.speak(text.slice(0, 400), speakLang);
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      activeAudioRef.current = audio;
      audio.onended = () => {
        URL.revokeObjectURL(url);
        if (activeAudioRef.current === audio) activeAudioRef.current = null;
      };
      await audio.play();
      return;
    } catch {
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        const utter = new SpeechSynthesisUtterance(text);
        utter.lang = speakLang === 'hi' ? 'hi-IN' : 'en-IN';
        window.speechSynthesis.speak(utter);
      }
    }
  };

  const dispatchChat = async (userText: string, overrideLang?: 'en' | 'hi', speakAfter = false) => {
    const replyLang = overrideLang || detectMessageLanguage(userText, language);
    if (replyLang !== language) {
      setLanguage(replyLang);
    }
    try {
      if (!isAuthenticated) {
        await loginDemoPersona(personaId);
      }
      const res = await api.chat(userText, replyLang);
      const result = res.result || {};
      const data = result.data || {};
      let replyText = data.message || '';
      if (result.status === 'needs_info' && data.next_question) {
        replyText = `${data.next_question.question} (${data.next_question.why})`;
      } else if (!replyText && data.schemes && Array.isArray(data.schemes)) {
        replyText =
          replyLang === 'hi'
            ? `आपके प्रोफ़ाइल के आधार पर ${data.schemes.length} योजनाएँ मिलीं (प्रारंभिक अनुमान):`
            : `Found ${data.schemes.length} scheme matches based on deterministic rules (preliminary estimate):`;
      } else if (data.reminders && Array.isArray(data.reminders)) {
        replyText = `You have ${data.reminders.length} active reminders. Next deadline: ${data.next_deadline || 'None'}.`;
      }
      if (!replyText) {
        replyText = `Routed to ${result.agent || 'assistant'} (${result.status || 'ok'}).`;
      }

      const aiReply: Message = {
        id: (Date.now() + 1).toString(),
        sender: 'ai',
        text: replyText,
        time: 'Just now',
        agent: result.agent,
        humanGate: result.human_gate,
        fromTrainedDb: Boolean(data.from_trained_db),
        nextQuestion: data.next_question,
        schemes: data.schemes,
      };
      setMessages((prev) => [...prev, aiReply]);
      playTts(replyText, replyLang, speakAfter);
    } catch (err: any) {
      const fallback =
        err?.message ||
        `Under ${activePersona.domicile} rules, your profile is being evaluated. Please ensure the backend server is running on port 8000.`;
      setMessages((prev) => [
        ...prev,
        { id: (Date.now() + 1).toString(), sender: 'ai', text: fallback, time: 'Just now' },
      ]);
      playTts(fallback, replyLang, speakAfter);
    }
  };

  const handleProfileQuickAnswer = async (field: string, answer: string) => {
    setMessages((prev) => [
      ...prev,
      { id: Date.now().toString(), sender: 'user', text: answer, time: 'Just now' },
    ]);
    try {
      const nxt = await api.profileAnswer(field, answer);
      if (nxt?.done) {
        const disc = await api.discover();
        setMessages((prev) => [
          ...prev,
          {
            id: (Date.now() + 1).toString(),
            sender: 'ai',
            text: 'Profile complete! Here are your deterministic scheme matches:',
            time: 'Just now',
            agent: 'discovery',
            schemes: disc.schemes,
          },
        ]);
      } else {
        setMessages((prev) => [
          ...prev,
          {
            id: (Date.now() + 1).toString(),
            sender: 'ai',
            text: `${nxt.question} (${nxt.why})`,
            time: 'Just now',
            agent: 'profile',
            nextQuestion: nxt,
          },
        ]);
      }
    } catch (err: any) {
      showToast(err?.message || 'Could not understand that answer. Please try again.');
    }
  };

  // Handle initial URL query if passed
  useEffect(() => {
    if (initialQuery && initialQuery.trim()) {
      setMessages((prev) => [
        ...prev,
        { id: Date.now().toString(), sender: 'user', text: initialQuery, time: 'Just now' },
      ]);
      dispatchChat(initialQuery);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialQuery]);

  useEffect(() => {
    chatBottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputText.trim()) return;
    const userText = inputText.trim();
    setMessages((prev) => [
      ...prev,
      { id: Date.now().toString(), sender: 'user', text: userText, time: 'Just now' },
    ]);
    setInputText('');
    dispatchChat(userText);
  };

  const handlePromptClick = (prompt: string) => {
    setInputText(prompt);
  };

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const toggleRecording = async () => {
    // Barge-in: AI must immediately go silent when user starts speaking
    stopAiSpeech();

    if (isRecording) {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {}
      }
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
        mediaRecorderRef.current.stop();
      }
      setIsRecording(false);
      return;
    }

    const SpeechRec =
      typeof window !== 'undefined' &&
      ((window as any).SpeechRecognition || (window as any).webkitSpeechRecognition);

    if (SpeechRec) {
      try {
        const rec = new SpeechRec();
        recognitionRef.current = rec;
        rec.continuous = true;
        rec.interimResults = true;
        rec.lang = language === 'hi' ? 'hi-IN' : 'en-IN';
        let finalTranscript = '';

        const scheduleSpeakAfter3s = (spoken: string) => {
          if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
          if (!spoken.trim()) return;
          setVoiceWaiting3s(true);
          silenceTimerRef.current = setTimeout(() => {
            setVoiceWaiting3s(false);
            try {
              rec.stop();
            } catch {}
            setIsRecording(false);
            const detected = detectMessageLanguage(spoken, language);
            setMessages((prev) => [
              ...prev,
              { id: Date.now().toString(), sender: 'user', text: spoken.trim(), time: 'Just now' },
            ]);
            setInputText('');
            dispatchChat(spoken.trim(), detected, true);
          }, SILENCE_WAIT_MS);
        };

        rec.onspeechstart = () => {
          stopAiSpeech();
        };

        rec.onresult = (event: any) => {
          stopAiSpeech();
          let interim = '';
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const t = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              finalTranscript += t + ' ';
            } else {
              interim += t;
            }
          }
          const combined = (finalTranscript + interim).trim();
          setInputText(combined);
          if (combined) {
            scheduleSpeakAfter3s(combined);
          }
        };

        rec.onspeechend = () => {
          const textNow = (finalTranscript || inputText).trim();
          if (textNow) {
            scheduleSpeakAfter3s(textNow);
          }
        };

        rec.onerror = () => {
          setIsRecording(false);
          setVoiceWaiting3s(false);
        };

        rec.start();
        setIsRecording(true);
        showToast(
          language === 'hi'
            ? 'सुन रहा हूँ... आपके रुकने के 3 सेकंड बाद AI बोलेगा।'
            : 'Listening... AI will stay silent while you speak and answer 3s after you stop.'
        );
        return;
      } catch {
        // fall through to MediaRecorder
      }
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const chunks: BlobPart[] = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) chunks.push(ev.data);
      };
      recorder.onstop = async () => {
        stream.getTracks().forEach((t) => t.stop());
        const blob = new Blob(chunks, { type: 'audio/webm' });
        let spoken = '';
        try {
          if (!isAuthenticated) await loginDemoPersona(personaId);
          const res = await api.transcribe(blob, language);
          spoken = res.text;
        } catch {
          spoken = language === 'hi' ? 'मुझे कौन सी योजनाएँ मिल सकती हैं?' : 'Which welfare schemes am I eligible for?';
        }
        setInputText(spoken);
        setVoiceWaiting3s(true);
        silenceTimerRef.current = setTimeout(() => {
          setVoiceWaiting3s(false);
          const detected = detectMessageLanguage(spoken, language);
          setMessages((prev) => [
            ...prev,
            { id: Date.now().toString(), sender: 'user', text: spoken, time: 'Just now' },
          ]);
          setInputText('');
          dispatchChat(spoken, detected, true);
        }, SILENCE_WAIT_MS);
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
      showToast('Recording... Stop mic and AI will reply after 3s silence.');
    } catch {
      setIsRecording(false);
      const sample = language === 'hi' ? 'मुझे कौन सी योजनाएँ मिल सकती हैं?' : 'Which welfare schemes am I eligible for?';
      setInputText(sample);
      showToast('Microphone unavailable; populated sample query.');
    }
  };

  // Workflow Quick Actions (Eligibility, Readiness Report, Guided Form Fill, Tracking & Alerts)
  const runWorkflowAction = async (kind: 'eligibility' | 'readiness' | 'prefill' | 'tracking') => {
    stopAiSpeech();
    try {
      if (!isAuthenticated) await loginDemoPersona(personaId);
      if (kind === 'eligibility') {
        const disc = await api.discover();
        const schemes = disc.schemes || [];
        const msg =
          language === 'hi'
            ? `आपकी प्रोफ़ाइल के लिए ${schemes.length} केंद्रीय और राज्य योजनाएँ मिलीं (सरल व्याख्या सहित):`
            : `Found ${schemes.length} Central & State schemes matched to your profile:`;
        setMessages((prev) => [
          ...prev,
          { id: Date.now().toString(), sender: 'ai', text: msg, time: 'Just now', schemes },
        ]);
        playTts(msg, language);
      } else if (kind === 'readiness' || kind === 'prefill') {
        let apps = await api.listApplications();
        if (apps.length === 0) {
          const created = await api.createApplication('pm-svanidhi');
          apps = [created];
        }
        const app = apps[0];
        if (kind === 'readiness') {
          const report = await api.computeReadiness(app.id);
          const msg =
            language === 'hi'
              ? `तैयारी रिपोर्ट (${app.scheme_id}): Red=${report.blocking.length}, Amber=${report.warning.length}, Green=${report.passed.length}`
              : `Readiness Report (${app.scheme_id}): ${report.blocking.length} Red (Blocking), ${report.warning.length} Amber (Warning), ${report.passed.length} Green (Passed).`;
          setMessages((prev) => [
            ...prev,
            { id: Date.now().toString(), sender: 'ai', text: msg, time: 'Just now', readiness: report },
          ]);
          playTts(msg, language);
        } else {
          if (!app.gates['3_readiness_approved']) {
            try {
              await api.computeReadiness(app.id);
              await api.approveGate3(app.id);
            } catch {
              // if blocking items exist, report readiness first
              const rep = await api.computeReadiness(app.id);
              setMessages((prev) => [
                ...prev,
                {
                  id: Date.now().toString(),
                  sender: 'ai',
                  text: 'Fix blocking items in Readiness Report before Guided Form Pre-fill (Citizen always submits):',
                  time: 'Just now',
                  readiness: rep,
                },
              ]);
              return;
            }
          }
          const prep = await api.prepareApplication(app.id);
          await api.prefillApplication(app.id);
          const msg =
            language === 'hi'
              ? `गाइडेड फॉर्म प्री-फिल तैयार है (${app.scheme_id})। अंतिम सबमिट हमेशा नागरिक द्वारा किया जाता है:`
              : `Guided Form Pre-fill ready for ${app.scheme_id}. Review fields below — citizen always performs the final submit:`;
          setMessages((prev) => [
            ...prev,
            { id: Date.now().toString(), sender: 'ai', text: msg, time: 'Just now', prefillFields: prep.form || {} },
          ]);
          playTts(msg, language);
        }
      } else if (kind === 'tracking') {
        const [apps, notif] = await Promise.all([api.listApplications(), api.notifications()]);
        const msg =
          language === 'hi'
            ? `आवेदन ट्रैकिंग (Draft / Ready / Submitted) और समय-सीमा अलर्ट:`
            : `Application Tracking (Draft, Ready, Submitted) & Deadline Alerts:`;
        setMessages((prev) => [
          ...prev,
          {
            id: Date.now().toString(),
            sender: 'ai',
            text: msg,
            time: 'Just now',
            trackingItems: apps,
            reminders: notif?.reminders || [],
          },
        ]);
        playTts(msg, language);
      }
    } catch (err: any) {
      showToast(err?.message || 'Workflow action failed.');
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    showToast(`Uploading ${file.name} to encrypted backend vault...`);
    try {
      if (!isAuthenticated) await loginDemoPersona(personaId);
      const doc = await api.uploadDocument(file);
      const auditRes = await api.auditDocument(doc.id);
      const findings = auditRes.findings || [];
      const blocking = findings.filter((f: any) => f.severity === 'blocking' || f.severity === 'unknown');
      const warnings = findings.filter((f: any) => f.severity === 'warning');
      const lines = findings.map(
        (f: any) =>
          `• [${String(f.severity || '').toUpperCase()}] ${f.message}${f.fix ? ` — Fix: ${f.fix}` : ''}`
      );
      const header =
        blocking.length > 0
          ? language === 'hi'
            ? `"${file.name}" में ${blocking.length} अवरोधक समस्या मिली (सही नहीं है):`
            : `"${file.name}" has ${blocking.length} blocking issue(s) (needs fix):`
          : warnings.length > 0
          ? language === 'hi'
            ? `"${file.name}" मान्य है, लेकिन ${warnings.length} चेतावनी है:`
            : `"${file.name}" is valid with ${warnings.length} warning(s):`
          : language === 'hi'
          ? `"${file.name}" बिल्कुल सही है! (SHA-256 सत्यापित, सभी जाँचें पास)`
          : `"${file.name}" is correct! (SHA-256 verified, all checks passed)`;
      const summary = [header, ...lines].join('\n');
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now().toString(),
          sender: 'user',
          text: `[Uploaded Document: ${file.name} (${(file.size / 1024).toFixed(1)} KB)]`,
          time: 'Just now',
        },
        {
          id: (Date.now() + 1).toString(),
          sender: 'ai',
          text: summary,
          time: 'Just now',
          agent: 'doc_auditor',
        },
      ]);
      showToast('Document uploaded & audited on backend!');
    } catch (err: any) {
      showToast(err?.message || 'Document upload failed.');
    }
  };

  return (
    <div className="min-h-screen bg-background text-on-surface flex">
      <Sidebar />

      <div className="lg:pl-64 pl-0 flex-1 flex flex-col min-h-screen w-full">
        <AppHeader />

        <main className="pt-20 px-4 sm:px-6 lg:px-8 pb-12 flex-1 max-w-7xl w-full mx-auto space-y-4">
          {/* Top Consultation Control Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-surface-container-high">
            <div className="flex items-center gap-2">
              <span className="material-symbols-outlined text-secondary text-2xl">neurology</span>
              <div>
                <h1 className="font-heading font-extrabold text-lg sm:text-xl text-primary">
                  {language === 'hi' ? 'सिविक AI योजना सहायक और कोपायलट' : 'Civic AI Scheme Assistant & Copilot'}
                </h1>
                <p className="text-xs text-on-surface-variant font-mono">
                  {language === 'hi'
                    ? 'सिविक रीज़निंग इंजन 3.2 · 46 आधिकारिक योजनाएँ और पोर्टल सिंक'
                    : 'Civic Reasoning Engine 3.2 · 46 Official Schemes & Portals Synced'}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => {
                  setTtsActive(!ttsActive);
                  showToast(!ttsActive ? 'Text-to-Speech active' : 'Text-to-Speech muted');
                }}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 transition-colors ${
                  ttsActive
                    ? 'bg-secondary-container text-on-secondary-container font-bold'
                    : 'bg-surface-container text-on-surface-variant'
                }`}
              >
                <span className="material-symbols-outlined text-base">
                  {ttsActive ? 'volume_up' : 'volume_off'}
                </span>
                <span>{ttsActive ? 'TTS Active' : 'TTS Muted'}</span>
              </button>

              <button
                type="button"
                onClick={() => {
                  setMessages([
                    {
                      id: '1',
                      sender: 'ai',
                      text: `Session reset. How can I assist you with government schemes today, ${activePersona.name}?`,
                      time: 'Just now',
                    },
                  ]);
                  showToast('Consultation session cleared');
                }}
                className="p-1.5 rounded-xl hover:bg-surface-container text-outline hover:text-on-surface transition-colors"
                title="Clear Consultation"
              >
                <span className="material-symbols-outlined text-base">restart_alt</span>
              </button>
            </div>
          </div>

          {/* Mobile View Switcher */}
          <div className="flex xl:hidden bg-surface-container p-1 rounded-xl text-xs font-semibold">
            <button
              onClick={() => setMobileTab('chat')}
              className={`flex-1 py-1.5 rounded-lg text-center transition-all ${
                mobileTab === 'chat' ? 'bg-white text-primary font-bold shadow-sm' : 'text-on-surface-variant'
              }`}
            >
              Chat Consultation
            </button>
            <button
              onClick={() => setMobileTab('profile')}
              className={`flex-1 py-1.5 rounded-lg text-center transition-all ${
                mobileTab === 'profile' ? 'bg-white text-primary font-bold shadow-sm' : 'text-on-surface-variant'
              }`}
            >
              Citizen Profile
            </button>
            <button
              onClick={() => setMobileTab('history')}
              className={`flex-1 py-1.5 rounded-lg text-center transition-all ${
                mobileTab === 'history' ? 'bg-white text-primary font-bold shadow-sm' : 'text-on-surface-variant'
              }`}
            >
              Past Sessions
            </button>
          </div>

          {/* 3-Column Consultation Layout */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left 3 Cols: Past Consultations & Safety */}
            <div
              className={`lg:col-span-3 space-y-4 ${
                mobileTab === 'history' ? 'block' : 'hidden xl:block'
              }`}
            >
              <div className="p-4 rounded-2xl bg-surface-container-lowest border border-surface-container-high shadow-sm space-y-3">
                <button
                  type="button"
                  onClick={() => {
                    setMessages([
                      {
                        id: Date.now().toString(),
                        sender: 'ai',
                        text: `New consultation opened for ${activePersona.name}. How can I help?`,
                        time: 'Just now',
                      },
                    ]);
                    showToast('Started new consultation session');
                  }}
                  className="w-full py-2.5 rounded-xl bg-primary text-white text-xs font-bold flex items-center justify-center gap-1.5 shadow-sm hover:bg-primary-container"
                >
                  <span className="material-symbols-outlined text-sm">add</span>
                  <span>New Consultation</span>
                </button>

                <div className="pt-2">
                  <span className="text-[10px] font-bold text-outline uppercase tracking-wider block mb-2">
                    Recent Sessions
                  </span>
                  <div className="space-y-1.5 text-xs">
                    <div className="p-2.5 rounded-xl bg-surface-container text-primary font-bold cursor-pointer flex items-center justify-between">
                      <span className="truncate">PM SVANidhi Eligibility</span>
                      <span className="text-[10px] font-mono text-secondary">Active</span>
                    </div>
                    <div
                      onClick={() =>
                        setInputText('How do I fix the name mismatch on my Income Certificate?')
                      }
                      className="p-2.5 rounded-xl hover:bg-surface-container-low text-on-surface-variant cursor-pointer flex items-center justify-between transition-colors"
                    >
                      <span className="truncate">Income Cert Mismatch</span>
                      <span className="text-[10px] font-mono text-outline">1d ago</span>
                    </div>
                    <div
                      onClick={() => setInputText('What is the eligibility for PMAY 2.0?')}
                      className="p-2.5 rounded-xl hover:bg-surface-container-low text-on-surface-variant cursor-pointer flex items-center justify-between transition-colors"
                    >
                      <span className="truncate">Post-Matric Checklist</span>
                      <span className="text-[10px] font-mono text-outline">3d ago</span>
                    </div>
                  </div>
                </div>
              </div>

              {/* MeitY Advisory Safeguard Card */}
              <div className="p-4 rounded-2xl bg-surface-container-low border border-surface-container-high text-xs text-on-surface-variant space-y-2">
                <div className="flex items-center gap-1.5 text-primary font-bold">
                  <span className="material-symbols-outlined text-secondary text-base">security</span>
                  <span>Statutory Safeguard</span>
                </div>
                <p className="text-[11px] leading-relaxed">
                  CivicEase AI complies with MeitY Advisory on Generative AI. All outputs cite verifiable official gazettes.
                </p>
              </div>
            </div>

            {/* Center 6 Cols: Chat Thread */}
            <div
              className={`lg:col-span-8 xl:col-span-6 space-y-4 ${
                mobileTab === 'chat' ? 'block' : 'hidden xl:block'
              }`}
            >
              {/* Six Features, One Voice-First Workflow Bar */}
              <div className="bg-surface-container-lowest rounded-2xl border border-surface-container-high p-3 shadow-sm space-y-2">
                <div className="flex items-center justify-between flex-wrap gap-2">
                  <span className="text-[10px] font-mono font-bold uppercase tracking-wider text-secondary">
                    {language === 'hi' ? '6 सुविधाएँ · वॉयस-फर्स्ट वर्कफ़्लो' : '6 Features · One Voice-First Workflow'}
                  </span>
                  {(isRecording || voiceWaiting3s) && (
                    <span className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 text-[10px] font-bold animate-pulse">
                      {voiceWaiting3s
                        ? language === 'hi'
                          ? '3 सेकंड प्रतीक्षा... AI अभी बोलेगा'
                          : 'Waiting 3s silence before AI speaks...'
                        : language === 'hi'
                        ? 'आप बोल रहे हैं · AI शांत है'
                        : 'You are speaking · AI is silent'}
                    </span>
                  )}
                </div>
                <div className="flex flex-wrap gap-1.5">
                  <button
                    type="button"
                    onClick={toggleRecording}
                    className={`px-2.5 py-1 rounded-lg text-[11px] font-bold border ${
                      isRecording ? 'bg-red-600 text-white border-red-600' : 'bg-surface-container-low text-primary border-surface-container-high hover:bg-surface-container'
                    }`}
                  >
                    🎙️ {language === 'hi' ? 'वॉयस-फर्स्ट' : 'Voice-First'}
                  </button>
                  <button
                    type="button"
                    onClick={() => runWorkflowAction('eligibility')}
                    className="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-surface-container-low text-primary border border-surface-container-high hover:bg-surface-container"
                  >
                    🔍 {language === 'hi' ? 'पात्रता मिलान' : 'Eligibility'}
                  </button>
                  <Link
                    href="/documents/audit"
                    className="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-surface-container-low text-primary border border-surface-container-high hover:bg-surface-container"
                  >
                    📄 {language === 'hi' ? 'दस्तावेज़ जाँच' : 'Document Check'}
                  </Link>
                  <button
                    type="button"
                    onClick={() => runWorkflowAction('prefill')}
                    className="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-surface-container-low text-primary border border-surface-container-high hover:bg-surface-container"
                  >
                    📝 {language === 'hi' ? 'गाइडेड फॉर्म' : 'Guided Form Fill'}
                  </button>
                  <button
                    type="button"
                    onClick={() => runWorkflowAction('readiness')}
                    className="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-surface-container-low text-primary border border-surface-container-high hover:bg-surface-container"
                  >
                    📊 {language === 'hi' ? 'तैयारी रिपोर्ट' : 'Readiness Report'}
                  </button>
                  <button
                    type="button"
                    onClick={() => runWorkflowAction('tracking')}
                    className="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-surface-container-low text-primary border border-surface-container-high hover:bg-surface-container"
                  >
                    🔔 {language === 'hi' ? 'ट्रैकिंग व अलर्ट' : 'Tracking & Alerts'}
                  </button>
                </div>
              </div>

              <div className="bg-surface-container-lowest rounded-2xl border border-surface-container-high shadow-sm p-4 sm:p-5 min-h-[460px] max-h-[580px] overflow-y-auto space-y-4">
                {messages.map((msg) => (
                  <div
                    key={msg.id}
                    className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
                  >
                    <div className="flex items-center gap-1.5 mb-1 px-1">
                      <span className="text-[10px] font-mono font-bold text-outline">
                        {msg.sender === 'ai' ? 'CivicEase AI Copilot' : activePersona.name}
                      </span>
                      <span className="text-[10px] font-mono text-outline">{msg.time}</span>
                    </div>

                    <div
                      className={`p-4 rounded-2xl text-xs leading-relaxed max-w-[95%] sm:max-w-[85%] ${
                        msg.sender === 'user'
                          ? 'bg-primary text-white rounded-tr-none shadow-sm'
                          : 'bg-surface-container-low border border-surface-container-high text-on-surface rounded-tl-none'
                      }`}
                    >
                      <p className="whitespace-pre-line">{msg.text}</p>
                      {msg.fromTrainedDb && (
                        <div className="mt-2 inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800 text-[10px] font-mono font-bold">
                          Trained DB Match · 0 tokens
                        </div>
                      )}

                      {msg.humanGate === 1 && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high">
                          <button
                            type="button"
                            onClick={() => grantConsent('profile', true)}
                            className="px-3 py-1.5 rounded-lg bg-secondary text-white text-[11px] font-bold hover:opacity-95"
                          >
                            Gate 1: Grant Profile Consent
                          </button>
                        </div>
                      )}

                      {msg.nextQuestion && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high space-y-2">
                          <div className="text-[10px] font-mono text-outline">
                            Field: {msg.nextQuestion.field}
                          </div>
                          {msg.nextQuestion.quick_replies && msg.nextQuestion.quick_replies.length > 0 && (
                            <div className="flex flex-wrap gap-1.5">
                              {msg.nextQuestion.quick_replies.map((qr) => (
                                <button
                                  key={qr}
                                  type="button"
                                  onClick={() => handleProfileQuickAnswer(msg.nextQuestion!.field, qr)}
                                  className="px-2.5 py-1 rounded-full bg-white border border-surface-container-high text-[11px] font-bold text-primary hover:bg-secondary hover:text-white transition-colors"
                                >
                                  {qr}
                                </button>
                              ))}
                            </div>
                          )}
                        </div>
                      )}

                      {msg.schemes && msg.schemes.length > 0 && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high space-y-2">
                          {msg.schemes.slice(0, 4).map((sc) => (
                            <div key={sc.scheme_id || sc.id} className="p-2.5 rounded-xl bg-white border border-surface-container-high flex items-center justify-between gap-2">
                              <div>
                                <div className="font-bold text-primary">{sc.name}</div>
                                <div className="text-[10px] text-on-surface-variant">
                                  {sc.benefit} · {sc.overall || 'matched'} · {sc.verification_status}
                                </div>
                              </div>
                              <Link
                                href={`/schemes?id=${encodeURIComponent(sc.scheme_id || sc.id || '')}`}
                                className="px-2.5 py-1 rounded-lg bg-primary text-white text-[10px] font-bold flex-shrink-0"
                              >
                                View
                              </Link>
                            </div>
                          ))}
                        </div>
                      )}

                      {msg.readiness && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high space-y-2">
                          <div className="flex flex-wrap gap-2 font-bold text-[11px]">
                            <span className="px-2 py-0.5 rounded bg-red-100 text-red-800">Red: {msg.readiness.blocking.length}</span>
                            <span className="px-2 py-0.5 rounded bg-amber-100 text-amber-800">Amber: {msg.readiness.warning.length}</span>
                            <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800">Green: {msg.readiness.passed.length}</span>
                          </div>
                          {[...msg.readiness.blocking, ...msg.readiness.warning].map((f, i) => (
                            <div key={i} className="p-2 rounded-lg bg-white border border-surface-container-high text-[11px]">
                              <span className="font-bold text-primary">[{f.code}]</span> {f.message} — <span className="text-secondary font-semibold">{f.fix}</span>
                            </div>
                          ))}
                        </div>
                      )}

                      {msg.prefillFields && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high space-y-2">
                          <div className="p-2.5 rounded-xl bg-white border border-surface-container-high font-mono text-[10px] space-y-1">
                            {Object.entries(msg.prefillFields).map(([k, v]) => (
                              <div key={k}><strong>{k}:</strong> {String(v)}</div>
                            ))}
                          </div>
                          <Link href="/applications" className="inline-block px-3 py-1.5 rounded-lg bg-secondary text-white text-[11px] font-bold">
                            Review & Submit (Citizen Always Submits) →
                          </Link>
                        </div>
                      )}

                      {msg.trackingItems && (
                        <div className="mt-3 pt-2 border-t border-surface-container-high space-y-2">
                          {msg.trackingItems.length === 0 ? (
                            <div className="text-[11px] text-on-surface-variant">No applications yet.</div>
                          ) : (
                            msg.trackingItems.map((a) => (
                              <div key={a.id} className="p-2 rounded-lg bg-white border border-surface-container-high flex items-center justify-between text-[11px]">
                                <span className="font-bold text-primary">{a.scheme_id}</span>
                                <span className="px-2 py-0.5 rounded bg-surface-container font-mono uppercase text-[10px]">{a.status}</span>
                              </div>
                            ))
                          )}
                          {(msg.reminders || []).map((r, i) => (
                            <div key={i} className="p-2 rounded-lg bg-amber-50 border border-amber-200 text-[11px] text-amber-900">
                              ⏰ {r.message || r.title} {r.due ? `(${r.due})` : ''}
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Structured Response Card from Stitch */}
                      {msg.structuredCard && (
                        <div className="mt-3 pt-3 border-t border-surface-container-high space-y-3">
                          <div className="p-3 rounded-xl bg-surface-container-lowest border border-surface-container-high">
                            <div className="flex items-center justify-between">
                              <span className="font-bold text-primary">PM SVANidhi Loan Scheme</span>
                              <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-bold">
                                98% Eligible
                              </span>
                            </div>
                            <div className="grid grid-cols-3 gap-2 mt-2 pt-2 border-t border-surface-container-high text-center">
                              <div className="p-1.5 rounded bg-surface-container-low">
                                <span className="text-[10px] text-outline block">1st Tranche</span>
                                <span className="font-bold text-primary">₹10,000</span>
                              </div>
                              <div className="p-1.5 rounded bg-surface-container-low">
                                <span className="text-[10px] text-outline block">2nd Tranche</span>
                                <span className="font-bold text-primary">₹20,000</span>
                              </div>
                              <div className="p-1.5 rounded bg-surface-container-low">
                                <span className="text-[10px] text-outline block">3rd Tranche</span>
                                <span className="font-bold text-primary">₹50,000</span>
                              </div>
                            </div>
                          </div>

                          <div className="space-y-1.5">
                            <span className="font-bold text-primary text-[11px] block">
                              Document Readiness: 2 of 3 Ready (66%)
                            </span>
                            <div className="space-y-1 text-[11px]">
                              <div className="flex items-center justify-between p-1.5 rounded bg-surface-container-lowest">
                                <span className="flex items-center gap-1.5">
                                  <span className="material-symbols-outlined text-secondary text-sm">verified</span>
                                  <span>Aadhaar-Linked Mobile</span>
                                </span>
                                <span className="text-secondary font-bold">Verified</span>
                              </div>
                              <div className="flex items-center justify-between p-1.5 rounded bg-surface-container-lowest">
                                <span className="flex items-center gap-1.5">
                                  <span className="material-symbols-outlined text-secondary text-sm">verified</span>
                                  <span>Vending Certificate / LOR</span>
                                </span>
                                <span className="text-secondary font-bold">BMC Reg #88219</span>
                              </div>
                              <div className="flex items-center justify-between p-1.5 rounded bg-amber-50 border border-amber-200">
                                <span className="flex items-center gap-1.5 text-amber-900">
                                  <span className="material-symbols-outlined text-amber-600 text-sm">warning</span>
                                  <span>Bank Passbook (Missing pages 3-4)</span>
                                </span>
                                <Link
                                  href="/documents/audit"
                                  className="text-amber-800 font-bold underline hover:text-amber-950"
                                >
                                  Fix Scan
                                </Link>
                              </div>
                            </div>
                          </div>

                          <div className="flex flex-wrap gap-2 pt-1">
                            <Link
                              href="/documents/audit"
                              className="px-3 py-1.5 rounded-lg bg-secondary text-white text-[11px] font-bold shadow-sm"
                            >
                              Audit Bank Passbook Now
                            </Link>
                            <a
                              href="https://pmsvanidhi.mohua.gov.in"
                              target="_blank"
                              rel="noreferrer"
                              className="px-3 py-1.5 rounded-lg bg-surface-container text-primary text-[11px] font-bold hover:bg-surface-container-high"
                            >
                              Official Portal
                            </a>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                <div ref={chatBottomRef} />
              </div>

              {/* Suggested Follow-up Chips */}
              <div className="flex items-center gap-2 overflow-x-auto pb-1 text-[11px]">
                {[
                  'How do I fix the name mismatch on my Income Certificate?',
                  'Can I apply for the PMAY-U 2.0 housing subsidy?',
                  'What is the interest rebate on PM SVANidhi 3rd tranche?',
                ].map((chip, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => handlePromptClick(chip)}
                    className="px-3 py-1 rounded-full bg-surface-container-lowest border border-surface-container-high text-on-surface-variant hover:text-primary hover:border-secondary transition-colors whitespace-nowrap shadow-sm"
                  >
                    {chip}
                  </button>
                ))}
              </div>

              {/* Chat Input Bar */}
              <form onSubmit={handleSend} className="relative flex items-center gap-2">
                <label
                  className="p-2.5 rounded-xl bg-surface-container-lowest border border-surface-container-high text-outline hover:text-primary transition-colors shadow-sm cursor-pointer"
                  title="Upload Document for Synthetic OCR"
                >
                  <input type="file" onChange={handleFileUpload} className="hidden" />
                  <span className="material-symbols-outlined text-lg">attach_file</span>
                </label>

                <div className="relative flex-1 flex items-center">
                  <input
                    type="text"
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    placeholder="Ask in Hindi, English, Marathi, Tamil... or upload document"
                    className="w-full h-11 pl-3 pr-12 bg-surface-container-lowest rounded-xl text-xs text-on-surface border border-surface-container-high focus:outline-none focus:border-secondary shadow-sm"
                  />
                  <button
                    type="button"
                    onClick={toggleRecording}
                    className={`absolute right-2 p-1.5 rounded-lg transition-colors ${
                      isRecording ? 'text-red-600 bg-red-100 animate-pulse' : 'text-outline hover:text-secondary'
                    }`}
                    title="Speak in your mother tongue"
                  >
                    <span className="material-symbols-outlined text-lg">mic</span>
                  </button>
                </div>

                <button
                  type="submit"
                  className="h-11 px-4 sm:px-5 rounded-xl bg-primary hover:bg-primary-container text-white text-xs font-bold flex items-center justify-center gap-1 shadow-sm transition-all"
                >
                  <span className="hidden sm:inline">Send</span>
                  <span className="material-symbols-outlined text-sm">send</span>
                </button>
              </form>
            </div>

            {/* Right 3 Cols: Citizen Context Summary */}
            <div
              className={`lg:col-span-4 xl:col-span-3 space-y-4 ${
                mobileTab === 'profile' ? 'block' : 'hidden xl:block'
              }`}
            >
              <div className="p-5 rounded-2xl bg-surface-container-lowest border border-surface-container-high shadow-sm space-y-4">
                <div className="flex items-center justify-between pb-2 border-b border-surface-container-high">
                  <span className="text-xs font-bold text-primary">Citizen Context Summary</span>
                  <span className="text-[10px] font-mono text-secondary font-bold">LIVE SYNC</span>
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Citizen</span>
                    <span className="font-bold text-primary">{activePersona.name}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Aadhaar UID</span>
                    <span className="font-mono text-on-surface">{activePersona.aadhaar}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Domicile</span>
                    <span className="text-on-surface">{activePersona.domicile}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Income Category</span>
                    <span className="font-bold text-primary">{activePersona.category}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Annual Income</span>
                    <span className="font-bold text-secondary">{activePersona.income}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-outline">Occupation</span>
                    <span className="text-on-surface">{activePersona.occupation}</span>
                  </div>
                </div>

                <div className="pt-3 border-t border-surface-container-high space-y-2">
                  <span className="text-[10px] font-bold text-outline uppercase block">High-Probability Schemes</span>
                  <div className="space-y-1.5 text-[11px]">
                    <div className="p-2 rounded-lg bg-surface-container-low flex items-center justify-between">
                      <span className="font-semibold text-primary">PM SVANidhi</span>
                      <span className="text-secondary font-bold">98% Match</span>
                    </div>
                    <div className="p-2 rounded-lg bg-surface-container-low flex items-center justify-between">
                      <span className="font-semibold text-primary">PMAY-Urban 2.0</span>
                      <span className="text-amber-600 font-bold">94% Match</span>
                    </div>
                    <div className="p-2 rounded-lg bg-surface-container-low flex items-center justify-between">
                      <span className="font-semibold text-primary">Ayushman Bharat</span>
                      <span className="text-secondary font-bold">100% Match</span>
                    </div>
                  </div>
                </div>

                {/* Upload Widget */}
                <label className="p-4 rounded-xl border border-dashed border-secondary/40 bg-secondary-container/10 text-center space-y-1 block cursor-pointer hover:bg-secondary-container/20 transition-colors">
                  <input type="file" onChange={handleFileUpload} className="hidden" />
                  <span className="material-symbols-outlined text-2xl text-secondary">cloud_upload</span>
                  <p className="text-xs font-bold text-primary">Upload Document to Vault</p>
                  <p className="text-[10px] text-outline">Aadhaar, Ration Card, Income Proof</p>
                </label>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

export function AssistantClient() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-background flex items-center justify-center p-4 text-xs font-mono text-outline">
          Initializing Civic AI Engine...
        </div>
      }
    >
      <AssistantContent />
    </Suspense>
  );
}

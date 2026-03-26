'use client';

import { useState, useRef, useCallback, useEffect } from 'react';

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || 'ws://localhost:8000';

export function useConversation() {
  const [messages, setMessages] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const [stage, setStage] = useState('greeting');
  const [properties, setProperties] = useState([]);
  const [lifestyleInsights, setLifestyleInsights] = useState([]);
  const [appointmentSlots, setAppointmentSlots] = useState([]);
  const [agentActions, setAgentActions] = useState([]);
  const [debugLogs, setDebugLogs] = useState([]);
  const [language, setLanguage] = useState(null); // "en" | "ar" | null
  const [languagePrompt, setLanguagePrompt] = useState(null); // data from backend
  const wsRef = useRef(null);
  const reconnectTimer = useRef(null);

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const ws = new WebSocket(`${WS_URL}/ws/conversation`);

    ws.onopen = () => {
      setIsConnected(true);
      console.log('🔗 WebSocket connected');
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        switch (data.type) {
          case 'message': {
            setIsTyping(false);
            const payload = data.data;
            const text =
              typeof payload === 'string'
                ? payload
                : payload?.text ?? payload?.content ?? String(payload);
            setMessages((prev) => [
              ...prev,
              {
                id: Date.now(),
                role: 'assistant',
                content: text,
                timestamp: new Date(),
              },
            ]);
          }
            if (data.data?.stage) setStage(data.data.stage);
            break;

          case 'typing':
            setIsTyping(true);
            break;

          case 'properties':
            setProperties(data.data || []);
            break;

          case 'lifestyle_insight':
            setLifestyleInsights((prev) => [...prev, data.data]);
            break;

          case 'appointment_slots':
            setAppointmentSlots(data.data || []);
            break;

          case 'agent_action':
            setAgentActions((prev) => [...prev, data.data]);
            // Clear property cards & appointment picker after successful booking
            if (data.data?.node === 'book_appointment' && data.data?.booking_id) {
              setProperties([]);
              setAppointmentSlots([]);
            }
            break;

          case 'transcription':
            // STT transcription came back — show as user message in chat
            if (data.data && typeof data.data === 'string' && data.data.trim()) {
              setMessages((prev) => [
                ...prev,
                {
                  id: Date.now(),
                  role: 'user',
                  content: data.data.trim(),
                  timestamp: new Date(),
                  fromVoice: true,
                },
              ]);
            }
            break;

          case 'debug_logs':
            // Batch of activity log entries from the backend
            if (Array.isArray(data.data)) {
              setDebugLogs((prev) => [...prev, ...data.data]);
            }
            break;

          case 'language_prompt':
            // Backend sent the language chooser data
            setLanguagePrompt(data.data);
            break;

          case 'error':
            console.error('Server error:', data.data);
            setIsTyping(false);
            break;

          default:
            console.log('Unknown event:', data);
        }
      } catch {
        console.log('Raw message:', event.data);
      }
    };

    ws.onclose = () => {
      setIsConnected(false);
      console.log('🔌 WebSocket disconnected');
    };

    ws.onerror = (err) => {
      console.error('WebSocket error:', err);
    };

    wsRef.current = ws;
  }, []);

  const disconnect = useCallback(() => {
    clearTimeout(reconnectTimer.current);
    wsRef.current?.close();
    wsRef.current = null;
    setIsConnected(false);
  }, []);

  const sendMessage = useCallback((text) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;

    setMessages((prev) => [
      ...prev,
      {
        id: Date.now(),
        role: 'user',
        content: text,
        timestamp: new Date(),
      },
    ]);

    wsRef.current.send(JSON.stringify({ type: 'text', content: text }));
    setIsTyping(true);
  }, []);

  const sendAudio = useCallback((audioBlob) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;

    audioBlob.arrayBuffer().then((buffer) => {
      wsRef.current.send(buffer);
      setIsTyping(true);
    });
  }, []);

  const sendLanguage = useCallback((langCode) => {
    if (!wsRef.current || wsRef.current.readyState !== WebSocket.OPEN) return;
    setLanguage(langCode);
    setLanguagePrompt(null); // Clear the prompt UI
    wsRef.current.send(JSON.stringify({ type: 'language', content: langCode }));
  }, []);

  const resetConversation = useCallback(() => {
    setMessages([]);
    setProperties([]);
    setLifestyleInsights([]);
    setAppointmentSlots([]);
    setAgentActions([]);
    setDebugLogs([]);
    setStage('greeting');
    setIsTyping(false);
    setLanguage(null);
    setLanguagePrompt(null);
    disconnect();
    setTimeout(() => connect(), 500);
  }, [connect, disconnect]);

  const clearDebugLogs = useCallback(() => {
    setDebugLogs([]);
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => disconnect();
  }, [disconnect]);

  return {
    messages,
    isConnected,
    isTyping,
    stage,
    properties,
    lifestyleInsights,
    appointmentSlots,
    agentActions,
    debugLogs,
    language,
    languagePrompt,
    connect,
    disconnect,
    sendMessage,
    sendAudio,
    sendLanguage,
    resetConversation,
    clearDebugLogs,
  };
}

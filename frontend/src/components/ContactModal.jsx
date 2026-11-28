import { useState, useEffect } from 'react';
import emailjs from '@emailjs/browser';
import { X, Mail, User, MessageSquare, Send, Loader2, CheckCircle2 } from 'lucide-react';

const SERVICE_ID = import.meta.env.VITE_EMAILJS_SERVICE_ID;
const TEMPLATE_ID = import.meta.env.VITE_EMAILJS_TEMPLATE_ID;
const PUBLIC_KEY = import.meta.env.VITE_EMAILJS_PUBLIC_KEY;

const inputStyle = {
  width: '100%',
  padding: '8px 10px 8px 30px',
  background: 'rgba(2, 6, 23, 0.6)',
  border: '1px solid #383B3D',
  borderRadius: 7,
  color: '#EDEFF0',
  fontSize: '12px',
  outline: 'none',
  boxSizing: 'border-box',
  fontFamily: 'Inter, sans-serif',
};

export default function ContactModal({ isOpen, onClose, user }) {
  const [name, setName] = useState(user?.name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [status, setStatus] = useState('idle'); // 'idle' | 'sending' | 'sent' | 'error'
  const [error, setError] = useState('');

  useEffect(() => {
    if (isOpen) {
      setName((prev) => prev || user?.name || '');
      setEmail((prev) => prev || user?.email || '');
      setStatus('idle');
      setError('');
    }
  }, [isOpen, user]);

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!name.trim()) {
      setError('Please enter your name.');
      return;
    }
    if (!email.includes('@')) {
      setError('Please enter a valid email address.');
      return;
    }
    if (!message.trim()) {
      setError('Please enter a message.');
      return;
    }
    if (!SERVICE_ID || !TEMPLATE_ID || !PUBLIC_KEY) {
      setError('EmailJS is not configured. Set VITE_EMAILJS_SERVICE_ID, VITE_EMAILJS_TEMPLATE_ID, and VITE_EMAILJS_PUBLIC_KEY in frontend/.env.');
      setStatus('error');
      return;
    }

    setStatus('sending');
    try {
      await emailjs.send(
        SERVICE_ID,
        TEMPLATE_ID,
        {
          from_name: name.trim(),
          from_email: email.trim(),
          reply_to: email.trim(),
          subject: subject.trim() || 'Prism Contact Form Inquiry',
          message: message.trim(),
        },
        { publicKey: PUBLIC_KEY }
      );
      setStatus('sent');
      setSubject('');
      setMessage('');
    } catch (err) {
      setStatus('error');
      setError(err?.text || err?.message || 'Failed to send message. Please try again.');
    }
  };

  return (
    <div
      onClick={onClose}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 50,
        background: 'rgba(0, 0, 0, 0.65)',
        backdropFilter: 'blur(6px)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: 16,
        fontFamily: 'Inter, sans-serif',
      }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        style={{
          width: '100%',
          maxWidth: 400,
          background: 'rgba(25, 27, 28, 0.96)',
          backdropFilter: 'blur(24px)',
          border: '1px solid #383B3D',
          borderRadius: 12,
          padding: 20,
          boxShadow: '0 20px 50px rgba(0, 0, 0, 0.6)',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
          <div>
            <h2 style={{ margin: 0, fontSize: '16px', fontWeight: 600, fontFamily: 'Space Grotesk, sans-serif', color: '#EDEFF0' }}>
              Contact Us
            </h2>
            <p style={{ margin: '3px 0 0', fontSize: '11.5px', color: '#9BA3A8' }}>
              Send us a message and we will get back to you.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close contact dialog"
            style={{
              background: 'none',
              border: '1px solid #383B3D',
              borderRadius: 6,
              padding: 5,
              cursor: 'pointer',
              color: '#9BA3A8',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <X size={13} />
          </button>
        </div>

        {status === 'sent' ? (
          <div style={{ textAlign: 'center', padding: '18px 8px' }}>
            <CheckCircle2 size={28} color="#86efac" style={{ margin: '0 auto 10px' }} />
            <p style={{ margin: '0 0 6px', fontSize: '13.5px', fontWeight: 600, color: '#EDEFF0' }}>
              Message sent
            </p>
            <p style={{ margin: '0 0 16px', fontSize: '11.5px', color: '#9BA3A8' }}>
              Thanks for reaching out. We received your email and will reply shortly.
            </p>
            <button
              type="button"
              onClick={onClose}
              style={{
                padding: '8px 18px',
                borderRadius: 7,
                border: 'none',
                background: '#EDEFF0',
                color: '#191B1C',
                fontWeight: 600,
                fontSize: '12px',
                cursor: 'pointer',
              }}
            >
              Done
            </button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ position: 'relative' }}>
              <User size={13} color="#7B8285" style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)' }} />
              <input
                type="text"
                placeholder="Your name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                style={inputStyle}
              />
            </div>

            <div style={{ position: 'relative' }}>
              <Mail size={13} color="#7B8285" style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)' }} />
              <input
                type="email"
                placeholder="Your email address"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                style={inputStyle}
              />
            </div>

            <div style={{ position: 'relative' }}>
              <MessageSquare size={13} color="#7B8285" style={{ position: 'absolute', left: 11, top: '50%', transform: 'translateY(-50%)' }} />
              <input
                type="text"
                placeholder="Subject (optional)"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                style={inputStyle}
              />
            </div>

            <textarea
              rows={4}
              placeholder="How can we help?"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              style={{
                ...inputStyle,
                padding: '9px 10px',
                resize: 'vertical',
                minHeight: 88,
                lineHeight: 1.5,
              }}
            />

            {error && (
              <div style={{
                fontSize: '11.5px',
                color: '#fca5a5',
                padding: '6px 10px',
                background: 'rgba(239, 68, 68, 0.08)',
                border: '1px solid rgba(239, 68, 68, 0.15)',
                borderRadius: 6,
              }}>
                {error}
              </div>
            )}

            <button
              type="submit"
              disabled={status === 'sending'}
              style={{
                padding: '9px',
                borderRadius: 7,
                border: 'none',
                cursor: status === 'sending' ? 'default' : 'pointer',
                background: '#EDEFF0',
                color: '#191B1C',
                fontWeight: 600,
                fontSize: '12.5px',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: 6,
                opacity: status === 'sending' ? 0.7 : 1,
              }}
            >
              {status === 'sending' ? <Loader2 size={13} style={{ animation: 'spin 1s linear infinite' }} /> : <Send size={12} />}
              {status === 'sending' ? 'Sending...' : 'Send Message'}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}

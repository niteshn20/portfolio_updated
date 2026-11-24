import React, { useState, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import {
  Github,
  Linkedin,
  Mail,
  Send,
  CheckCircle2,
  AlertTriangle,
  RefreshCw,
  Clock,
  RotateCcw,
} from 'lucide-react';
import { contactData } from './contact';
import { useSocialLinks } from '../../context/PortfolioContext';
import { SectionHeading } from '../../components/SectionHeading';
import { Button } from '../../components/Button';
import { contactDraftStorage, generateUUID } from '../../utils/contactDraftStorage';
import { BASE_URL } from '../../api/client';
import '../../styles/contact.css';

interface FormErrorState {
  title: string;
  message: string;
}

export const Contact: React.FC = () => {
  const { header, contactInfo } = contactData;
  const cmsSocialLinks = useSocialLinks();
  const socials = cmsSocialLinks && cmsSocialLinks.length > 0 ? cmsSocialLinks : contactInfo.socials;

  const [formSubmitted, setFormSubmitted] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isColdStarting, setIsColdStarting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<FormErrorState | null>(null);
  const [honeypot, setHoneypot] = useState('');
  const [idempotencyKey, setIdempotencyKey] = useState<string>(() => generateUUID());

  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
  });

  const coldStartTimerRef = useRef<number | null>(null);
  // Track last submitted content snapshot for smart idempotency key rotation on edit
  const lastSubmittedSnapshot = useRef<{
    name: string;
    email: string;
    subject: string;
    message: string;
  } | null>(null);

  // Restore draft from localStorage (with 24h TTL) on initial load
  useEffect(() => {
    const savedDraft = contactDraftStorage.getDraft();
    if (savedDraft) {
      setFormData({
        name: savedDraft.name,
        email: savedDraft.email,
        subject: savedDraft.subject,
        message: savedDraft.message,
      });
      if (savedDraft.idempotencyKey) {
        setIdempotencyKey(savedDraft.idempotencyKey);
      }
    }
  }, []);

  // Auto-save draft on any input change with smart idempotency key rotation
  const handleInputChange = (field: 'name' | 'email' | 'subject' | 'message', value: string) => {
    const updated = { ...formData, [field]: value };
    setFormData(updated);

    // If the visitor previously attempted submission and now modifies content,
    // generate a fresh idempotency key to prevent accidental replay of outdated revisions.
    let activeKey = idempotencyKey;
    if (lastSubmittedSnapshot.current) {
      const snap = lastSubmittedSnapshot.current;
      const contentChanged =
        snap.name !== updated.name ||
        snap.email !== updated.email ||
        snap.subject !== updated.subject ||
        snap.message !== updated.message;

      if (contentChanged) {
        activeKey = generateUUID();
        setIdempotencyKey(activeKey);
        lastSubmittedSnapshot.current = null; // Clear snapshot until next submission attempt
      }
    }

    contactDraftStorage.saveDraft({ ...updated, idempotencyKey: activeKey });
    // Dismiss transient validation error if user resumes typing
    if (errorMessage && errorMessage.title === 'Validation Error') {
      setErrorMessage(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;

    // Basic client check
    if (!formData.name.trim() || !formData.email.trim() || !formData.message.trim()) {
      setErrorMessage({
        title: 'Validation Error',
        message: 'Please fill in your name, email address, and message.',
      });
      return;
    }

    // Record snapshot of content currently being submitted
    lastSubmittedSnapshot.current = { ...formData };
    setIsSubmitting(true);
    setIsColdStarting(false);
    setErrorMessage(null);

    // Warm-up / cold start warning if request takes longer than 3.5s
    coldStartTimerRef.current = window.setTimeout(() => {
      setIsColdStarting(true);
    }, 3500);

    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), 30000); // 30s timeout
    const endpoint = `${BASE_URL}/api/portfolio/contact`;

    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Idempotency-Key': idempotencyKey,
        },
        body: JSON.stringify({
          name: formData.name,
          email: formData.email,
          subject: formData.subject,
          message: formData.message,
          website_hp: honeypot || undefined,
          idempotency_key: idempotencyKey,
        }),
        signal: controller.signal,
      });

      if (coldStartTimerRef.current) clearTimeout(coldStartTimerRef.current);
      clearTimeout(timeoutId);
      setIsColdStarting(false);

      if (res.ok) {
        const data = await res.json().catch(() => ({}));
        if (data.success && data.persisted) {
          // Guaranteed persistence confirmed by backend
          contactDraftStorage.clearDraft();
          setFormSubmitted(true);
          setErrorMessage(null);
          return;
        }
      }

      // Handle specific HTTP error codes
      if (res.status === 429) {
        const errData = await res.json().catch(() => ({}));
        setErrorMessage({
          title: 'Rate Limit Reached',
          message:
            errData.detail ||
            'You have submitted multiple messages recently. Please wait a few minutes before trying again, or use the direct email link below.',
        });
        return;
      }

      if (res.status === 422) {
        const errData = await res.json().catch(() => ({}));
        const detailMsg =
          Array.isArray(errData.detail) && errData.detail[0]?.msg
            ? errData.detail[0].msg
            : 'Please ensure all fields are filled out properly and your email address is valid.';
        setErrorMessage({
          title: 'Validation Error',
          message: detailMsg,
        });
        return;
      }

      // 500, 502, 503 or unexpected responses
      setErrorMessage({
        title: 'Unable to send your message',
        message:
          'The contact service is temporarily unavailable. Your message has not been confirmed as received. Please try again later or contact me directly using the email link below.',
      });
    } catch (err: any) {
      if (coldStartTimerRef.current) clearTimeout(coldStartTimerRef.current);
      clearTimeout(timeoutId);
      setIsColdStarting(false);

      if (err.name === 'AbortError') {
        setErrorMessage({
          title: 'Unable to send your message',
          message:
            'The contact service request timed out after 30 seconds (likely waking up from a cold start). Your message has not been confirmed as received. Please try again or contact me directly using the email link below.',
        });
      } else {
        setErrorMessage({
          title: 'Unable to send your message',
          message:
            'The contact service is temporarily unavailable. Your message has not been confirmed as received. Please try again later or contact me directly using the email link below.',
        });
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleResetForNewMessage = () => {
    setFormSubmitted(false);
    setErrorMessage(null);
    lastSubmittedSnapshot.current = null;
    setFormData({ name: '', email: '', subject: '', message: '' });
    setIdempotencyKey(generateUUID());
  };

  const renderSocialIcon = (iconName: string) => {
    switch (iconName) {
      case 'github':
        return <Github size={20} />;
      case 'linkedin':
        return <Linkedin size={20} />;
      default:
        return <Mail size={20} />;
    }
  };

  const mailtoFallbackUrl = `mailto:niteshn1235@gmail.com?subject=${encodeURIComponent(
    formData.subject.trim() || 'Portfolio Inquiry'
  )}&body=${encodeURIComponent(
    `Name: ${formData.name}\nEmail: ${formData.email}\n\nMessage:\n${formData.message}`
  )}`;

  return (
    <div className="contact-page">
      <section className="section-pad container" aria-label="Contact and Inquiries">
        <SectionHeading
          tag={header.tag}
          title={header.title}
          subtitle={header.subtitle}
        />

        <div className="contact-layout-grid">
          {/* Left: Contact Info & Channels */}
          <motion.div
            className="contact-info-panel"
            initial={{ opacity: 0, x: -30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          >
            <h3 className="contact-intro-title">{contactInfo.heading}</h3>
            <p className="contact-intro-desc">{contactInfo.invitationText}</p>

            <div className="contact-links-list">
              {socials.map((channel) => (
                <a
                  key={channel.platform}
                  href={channel.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="contact-channel-card"
                  aria-label={channel.label}
                >
                  <div className="contact-icon-bubble">
                    {renderSocialIcon(channel.iconName)}
                  </div>
                  <div>
                    <div className="contact-channel-platform">{channel.platform}</div>
                    <div className="contact-channel-label">{channel.label}</div>
                  </div>
                </a>
              ))}
            </div>
          </motion.div>

          {/* Right: Contact Form */}
          <motion.div
            className="contact-form-card"
            initial={{ opacity: 0, x: 30 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.6, delay: 0.1, ease: [0.16, 1, 0.3, 1] }}
          >
            {formSubmitted ? (
              <div className="form-success-banner" role="status">
                <CheckCircle2 size={26} style={{ flexShrink: 0, marginTop: '2px' }} />
                <div>
                  <strong style={{ display: 'block', fontSize: '1rem', marginBottom: '0.25rem' }}>
                    Your message has been submitted successfully.
                  </strong>
                  <p style={{ margin: 0, fontSize: '0.875rem', lineHeight: 1.5 }}>
                    Thank you for reaching out. I'll get back to you shortly.
                  </p>
                  <button
                    type="button"
                    onClick={handleResetForNewMessage}
                    className="btn-reset-form"
                  >
                    <RotateCcw size={14} /> Send another message
                  </button>
                </div>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="contact-form" noValidate>
                {/* Cold Start Indicator */}
                {isColdStarting && (
                  <div className="form-cold-start-banner" role="status">
                    <Clock size={18} className="animate-spin" />
                    <span>
                      Connecting to contact service (waking up server)... please hold on a few seconds.
                    </span>
                  </div>
                )}

                {/* Fallback Error Banner with Retry and Direct Email Link */}
                {errorMessage && (
                  <div className="form-error-banner" role="alert">
                    <div className="form-error-header">
                      <AlertTriangle size={20} />
                      <span>{errorMessage.title}</span>
                    </div>
                    <p className="form-error-message">{errorMessage.message}</p>
                    <div className="form-error-actions">
                      <button
                        type="button"
                        onClick={handleSubmit}
                        disabled={isSubmitting}
                        className="btn-retry-action"
                      >
                        <RefreshCw size={14} className={isSubmitting ? 'animate-spin' : ''} />
                        Retry Submission
                      </button>
                      <a
                        href={mailtoFallbackUrl}
                        className="btn-mailto-fallback"
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        <Mail size={14} /> Direct Email Fallback
                      </a>
                    </div>
                  </div>
                )}

                {/* Honeypot Spam Trap (Visually hidden) */}
                <div className="honeypot-field" aria-hidden="true">
                  <label htmlFor="website_hp">Leave this field blank</label>
                  <input
                    id="website_hp"
                    type="text"
                    name="website_hp"
                    value={honeypot}
                    onChange={(e) => setHoneypot(e.target.value)}
                    tabIndex={-1}
                    autoComplete="off"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-name" className="form-label">
                    Name
                  </label>
                  <input
                    id="contact-name"
                    type="text"
                    required
                    disabled={isSubmitting}
                    placeholder={contactInfo.formPlaceholders.name}
                    value={formData.name}
                    onChange={(e) => handleInputChange('name', e.target.value)}
                    className="form-input"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-email" className="form-label">
                    Email Address
                  </label>
                  <input
                    id="contact-email"
                    type="email"
                    required
                    disabled={isSubmitting}
                    placeholder={contactInfo.formPlaceholders.email}
                    value={formData.email}
                    onChange={(e) => handleInputChange('email', e.target.value)}
                    className="form-input"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-subject" className="form-label">
                    Subject
                  </label>
                  <input
                    id="contact-subject"
                    type="text"
                    required
                    disabled={isSubmitting}
                    placeholder={contactInfo.formPlaceholders.subject}
                    value={formData.subject}
                    onChange={(e) => handleInputChange('subject', e.target.value)}
                    className="form-input"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="contact-message" className="form-label">
                    Message
                  </label>
                  <textarea
                    id="contact-message"
                    required
                    disabled={isSubmitting}
                    placeholder={contactInfo.formPlaceholders.message}
                    value={formData.message}
                    onChange={(e) => handleInputChange('message', e.target.value)}
                    className="form-textarea"
                  />
                </div>

                <Button
                  type="submit"
                  variant="primary"
                  disabled={isSubmitting}
                  icon={
                    isSubmitting ? (
                      <RefreshCw size={16} className="animate-spin" />
                    ) : (
                      <Send size={16} />
                    )
                  }
                >
                  {isSubmitting ? 'Sending Message...' : contactInfo.formPlaceholders.submitButton}
                </Button>
              </form>
            )}
          </motion.div>
        </div>
      </section>
    </div>
  );
};

export default Contact;

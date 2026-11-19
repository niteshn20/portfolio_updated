import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Github, Linkedin, Mail, Send, CheckCircle2 } from 'lucide-react';
import { contactData } from './contact';
import { SectionHeading } from '../../components/SectionHeading';
import { Button } from '../../components/Button';
import '../../styles/contact.css';

export const Contact: React.FC = () => {
  const { header, contactInfo } = contactData;
  const [formSubmitted, setFormSubmitted] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (formData.name && formData.email && formData.message) {
      setFormSubmitted(true);
    }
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
              {contactInfo.socials.map((channel) => (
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
                <CheckCircle2 size={24} />
                <div>
                  <strong>Message sent successfully!</strong>
                  <p style={{ margin: 0, fontSize: '0.875rem' }}>
                    Thank you for reaching out. I will get back to you shortly.
                  </p>
                </div>
              </div>
            ) : (
              <form onSubmit={handleSubmit} className="contact-form">
                <div className="form-group">
                  <label htmlFor="contact-name" className="form-label">
                    Name
                  </label>
                  <input
                    id="contact-name"
                    type="text"
                    required
                    placeholder={contactInfo.formPlaceholders.name}
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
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
                    placeholder={contactInfo.formPlaceholders.email}
                    value={formData.email}
                    onChange={(e) => setFormData({ ...formData, email: e.target.value })}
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
                    placeholder={contactInfo.formPlaceholders.subject}
                    value={formData.subject}
                    onChange={(e) => setFormData({ ...formData, subject: e.target.value })}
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
                    placeholder={contactInfo.formPlaceholders.message}
                    value={formData.message}
                    onChange={(e) => setFormData({ ...formData, message: e.target.value })}
                    className="form-textarea"
                  />
                </div>

                <Button type="submit" variant="primary" icon={<Send size={16} />}>
                  {contactInfo.formPlaceholders.submitButton}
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

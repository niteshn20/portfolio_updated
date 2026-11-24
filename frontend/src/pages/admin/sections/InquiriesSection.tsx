import React, { useState, useEffect, useCallback } from 'react';
import {
  Mail,
  Search,
  CheckCircle,
  Trash2,
  RefreshCw,
  X,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import { InquiryItem, InquiryStats } from '../../../types/cms';
import { adminApi } from '../../../api/adminApi';

interface InquiriesSectionProps {
  onToast: (type: 'success' | 'error' | 'info', message: string) => void;
  onUnreadCountChange?: () => void;
}

export const InquiriesSection: React.FC<InquiriesSectionProps> = ({ onToast, onUnreadCountChange }) => {
  const [inquiries, setInquiries] = useState<InquiryItem[]>([]);
  const [stats, setStats] = useState<InquiryStats>({ total: 0, unread: 0, read: 0, failed_email: 0 });
  const [isLoading, setIsLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState<'all' | 'unread' | 'read'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [totalCount, setTotalCount] = useState(0);
  const [selectedInquiry, setSelectedInquiry] = useState<InquiryItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const fetchStats = useCallback(async () => {
    try {
      const data = await adminApi.getInquiryStats();
      setStats(data);
    } catch {
      // Non-critical, fallback to count
    }
  }, []);

  const fetchInquiries = useCallback(async () => {
    setIsLoading(true);
    try {
      const response = await adminApi.getInquiries({
        status: statusFilter,
        search: searchQuery.trim() || undefined,
        page: currentPage,
        per_page: pageSize,
      });
      setInquiries(response.items);
      setTotalCount(response.total);
    } catch (err: any) {
      onToast('error', err.message || 'Failed to fetch inquiries.');
    } finally {
      setIsLoading(false);
    }
  }, [statusFilter, searchQuery, currentPage, pageSize, onToast]);

  // Reset to page 1 when filter or search changes
  const handleFilterChange = (tab: 'all' | 'unread' | 'read') => {
    setStatusFilter(tab);
    setCurrentPage(1);
  };

  const handleSearchChange = (val: string) => {
    setSearchQuery(val);
    setCurrentPage(1);
  };

  useEffect(() => {
    fetchStats();
    fetchInquiries();
  }, [fetchStats, fetchInquiries]);

  const handleToggleRead = async (inquiry: InquiryItem) => {
    try {
      if (inquiry.is_read) {
        const updated = await adminApi.markInquiryUnread(inquiry.id);
        setInquiries((prev) => prev.map((item) => (item.id === inquiry.id ? updated : item)));
        if (selectedInquiry?.id === inquiry.id) setSelectedInquiry(updated);
        onToast('info', 'Inquiry marked as unread.');
      } else {
        const updated = await adminApi.markInquiryRead(inquiry.id);
        setInquiries((prev) => prev.map((item) => (item.id === inquiry.id ? updated : item)));
        if (selectedInquiry?.id === inquiry.id) setSelectedInquiry(updated);
        onToast('success', 'Inquiry marked as read.');
      }
      fetchStats();
      onUnreadCountChange?.();
    } catch (err: any) {
      onToast('error', err.message || 'Failed to update read status.');
    }
  };

  const handleDelete = async (inquiryId: string) => {
    if (!window.confirm('Are you sure you want to permanently delete this inquiry?')) return;
    setIsDeleting(true);
    try {
      await adminApi.deleteInquiry(inquiryId);
      setInquiries((prev) => prev.filter((item) => item.id !== inquiryId));
      if (selectedInquiry?.id === inquiryId) setSelectedInquiry(null);
      onToast('success', 'Inquiry deleted successfully.');
      fetchStats();
      onUnreadCountChange?.();
    } catch (err: any) {
      onToast('error', err.message || 'Failed to delete inquiry.');
    } finally {
      setIsDeleting(false);
    }
  };

  const formatDate = (isoString: string) => {
    try {
      const date = new Date(isoString);
      return date.toLocaleDateString(undefined, {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
      });
    } catch {
      return isoString;
    }
  };

  return (
    <div className="cms-section-container">
      {/* Section Header */}
      <div className="cms-section-header">
        <div>
          <h2 className="cms-section-title">Inquiries & Contact Messages</h2>
          <p className="cms-section-desc">
            Direct messages received from visitors through the portfolio contact form.
          </p>
        </div>
        <button
          type="button"
          onClick={() => {
            fetchStats();
            fetchInquiries();
          }}
          className="cms-btn cms-btn-secondary"
          title="Refresh Inquiries"
        >
          <RefreshCw size={16} className={isLoading ? 'animate-spin' : ''} />
          Refresh
        </button>
      </div>

      {/* Metrics Row */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
        <div style={{ background: '#FFFFFF', border: '1px solid #E5E7EB', borderRadius: '8px', padding: '1rem 1.25rem' }}>
          <div style={{ color: '#6B7280', fontSize: '0.8125rem', fontWeight: 500, textTransform: 'uppercase' }}>Total Inquiries</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#111827', marginTop: '0.25rem' }}>{stats.total}</div>
        </div>
        <div style={{ background: '#FFFFFF', border: stats.unread > 0 ? '1px solid #93C5FD' : '1px solid #E5E7EB', borderRadius: '8px', padding: '1rem 1.25rem' }}>
          <div style={{ color: stats.unread > 0 ? '#2563EB' : '#6B7280', fontSize: '0.8125rem', fontWeight: 500, textTransform: 'uppercase' }}>Unread Messages</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: stats.unread > 0 ? '#2563EB' : '#111827', marginTop: '0.25rem' }}>{stats.unread}</div>
        </div>
        <div style={{ background: '#FFFFFF', border: '1px solid #E5E7EB', borderRadius: '8px', padding: '1rem 1.25rem' }}>
          <div style={{ color: '#6B7280', fontSize: '0.8125rem', fontWeight: 500, textTransform: 'uppercase' }}>Read Messages</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 700, color: '#111827', marginTop: '0.25rem' }}>{stats.read}</div>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '1rem', marginBottom: '1.25rem' }}>
        <div style={{ display: 'flex', gap: '0.5rem', background: '#F3F4F6', padding: '4px', borderRadius: '6px' }}>
          {(['all', 'unread', 'read'] as const).map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => handleFilterChange(tab)}
              style={{
                border: 'none',
                background: statusFilter === tab ? '#FFFFFF' : 'transparent',
                color: statusFilter === tab ? '#111827' : '#6B7280',
                padding: '0.4rem 0.85rem',
                borderRadius: '4px',
                fontSize: '0.85rem',
                fontWeight: statusFilter === tab ? 600 : 500,
                cursor: 'pointer',
                boxShadow: statusFilter === tab ? '0 1px 2px rgba(0,0,0,0.06)' : 'none',
                textTransform: 'capitalize',
              }}
            >
              {tab}
            </button>
          ))}
        </div>

        <div style={{ position: 'relative', minWidth: '260px' }}>
          <Search size={16} style={{ position: 'absolute', left: '10px', top: '50%', transform: 'translateY(-50%)', color: '#9CA3AF' }} />
          <input
            type="text"
            placeholder="Search sender, email, subject..."
            value={searchQuery}
            onChange={(e) => handleSearchChange(e.target.value)}
            style={{
              width: '100%',
              padding: '0.45rem 0.85rem 0.45rem 2.2rem',
              border: '1px solid #D1D5DB',
              borderRadius: '6px',
              fontSize: '0.875rem',
              outline: 'none',
            }}
          />
        </div>
      </div>

      {/* Inquiries Table */}
      {isLoading ? (
        <div style={{ textAlign: 'center', padding: '3rem', color: '#6B7280' }}>Loading inquiries...</div>
      ) : inquiries.length === 0 ? (
        <div style={{ textAlign: 'center', padding: '4rem 1rem', background: '#FFFFFF', border: '1px solid #E5E7EB', borderRadius: '8px' }}>
          <Mail size={36} style={{ color: '#9CA3AF', margin: '0 auto 1rem' }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: '#374151', marginBottom: '0.25rem' }}>No Inquiries Found</h3>
          <p style={{ color: '#6B7280', fontSize: '0.875rem', margin: 0 }}>
            {searchQuery ? 'No messages match your search filter.' : 'No inquiries have been received yet.'}
          </p>
        </div>
      ) : (
        <div style={{ background: '#FFFFFF', border: '1px solid #E5E7EB', borderRadius: '8px', overflow: 'hidden' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#F9FAFB', borderBottom: '1px solid #E5E7EB', color: '#4B5563', fontSize: '0.75rem', textTransform: 'uppercase' }}>
                <th style={{ padding: '0.75rem 1rem' }}>Sender</th>
                <th style={{ padding: '0.75rem 1rem' }}>Subject & Preview</th>
                <th style={{ padding: '0.75rem 1rem' }}>Received</th>
                <th style={{ padding: '0.75rem 1rem', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {inquiries.map((item) => (
                <tr
                  key={item.id}
                  style={{
                    borderBottom: '1px solid #F3F4F6',
                    backgroundColor: !item.is_read ? '#F0F9FF' : 'transparent',
                    cursor: 'pointer',
                  }}
                  onClick={() => setSelectedInquiry(item)}
                >
                  <td style={{ padding: '0.85rem 1rem' }}>
                    <div style={{ fontWeight: !item.is_read ? 700 : 500, color: '#111827' }}>{item.name}</div>
                    <div style={{ color: '#6B7280', fontSize: '0.8125rem' }}>{item.email}</div>
                  </td>
                  <td style={{ padding: '0.85rem 1rem', maxWidth: '350px' }}>
                    <div style={{ fontWeight: !item.is_read ? 700 : 500, color: '#111827', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {item.subject}
                    </div>
                    <div style={{ color: '#6B7280', fontSize: '0.8125rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {item.message}
                    </div>
                  </td>
                  <td style={{ padding: '0.85rem 1rem', color: '#6B7280', whiteSpace: 'nowrap' }}>
                    {formatDate(item.created_at)}
                  </td>
                  <td style={{ padding: '0.85rem 1rem', textAlign: 'right' }} onClick={(e) => e.stopPropagation()}>
                    <button
                      type="button"
                      onClick={() => handleToggleRead(item)}
                      style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#4B5563', padding: '4px 6px', marginRight: '4px' }}
                      title={item.is_read ? 'Mark as Unread' : 'Mark as Read'}
                    >
                      <CheckCircle size={16} color={item.is_read ? '#10B981' : '#9CA3AF'} />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleDelete(item.id)}
                      disabled={isDeleting}
                      style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#EF4444', padding: '4px 6px' }}
                      title="Delete Inquiry"
                    >
                      <Trash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Pagination Controls */}
          <div
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'space-between',
              alignItems: 'center',
              padding: '0.85rem 1.25rem',
              borderTop: '1px solid #E5E7EB',
              background: '#F9FAFB',
              fontSize: '0.8125rem',
              color: '#4B5563',
              gap: '0.75rem',
            }}
          >
            <div>
              Showing {totalCount === 0 ? 0 : (currentPage - 1) * pageSize + 1} to{' '}
              {Math.min(currentPage * pageSize, totalCount)} of {totalCount} inquiries
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <span>Per page:</span>
                <select
                  value={pageSize}
                  onChange={(e) => {
                    setPageSize(Number(e.target.value));
                    setCurrentPage(1);
                  }}
                  style={{
                    border: '1px solid #D1D5DB',
                    borderRadius: '4px',
                    padding: '2px 6px',
                    fontSize: '0.8125rem',
                    background: '#FFFFFF',
                  }}
                >
                  <option value={10}>10</option>
                  <option value={20}>20</option>
                  <option value={50}>50</option>
                </select>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <button
                  type="button"
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                  style={{
                    border: '1px solid #D1D5DB',
                    borderRadius: '4px',
                    background: currentPage === 1 ? '#F3F4F6' : '#FFFFFF',
                    color: currentPage === 1 ? '#9CA3AF' : '#374151',
                    padding: '4px 8px',
                    cursor: currentPage === 1 ? 'not-allowed' : 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '2px',
                  }}
                  title="Previous Page"
                >
                  <ChevronLeft size={14} /> Prev
                </button>

                <span style={{ fontWeight: 600, padding: '0 4px' }}>
                  Page {currentPage} of {Math.max(1, Math.ceil(totalCount / pageSize))}
                </span>

                <button
                  type="button"
                  onClick={() =>
                    setCurrentPage((p) =>
                      Math.min(Math.max(1, Math.ceil(totalCount / pageSize)), p + 1)
                    )
                  }
                  disabled={currentPage >= Math.ceil(totalCount / pageSize) || totalCount === 0}
                  style={{
                    border: '1px solid #D1D5DB',
                    borderRadius: '4px',
                    background:
                      currentPage >= Math.ceil(totalCount / pageSize) || totalCount === 0
                        ? '#F3F4F6'
                        : '#FFFFFF',
                    color:
                      currentPage >= Math.ceil(totalCount / pageSize) || totalCount === 0
                        ? '#9CA3AF'
                        : '#374151',
                    padding: '4px 8px',
                    cursor:
                      currentPage >= Math.ceil(totalCount / pageSize) || totalCount === 0
                        ? 'not-allowed'
                        : 'pointer',
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '2px',
                  }}
                  title="Next Page"
                >
                  Next <ChevronRight size={14} />
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Inquiry Detail Modal */}
      {selectedInquiry && (
        <div
          style={{
            position: 'fixed',
            inset: 0,
            backgroundColor: 'rgba(0, 0, 0, 0.5)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            padding: '1rem',
            zIndex: 9999,
          }}
          onClick={() => setSelectedInquiry(null)}
        >
          <div
            style={{
              backgroundColor: '#FFFFFF',
              borderRadius: '8px',
              maxWidth: '650px',
              width: '100%',
              maxHeight: '90vh',
              overflowY: 'auto',
              boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1)',
            }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div style={{ padding: '1.25rem 1.5rem', borderBottom: '1px solid #E5E7EB', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '1.2rem', fontWeight: 600, color: '#111827' }}>
                  {selectedInquiry.subject}
                </h3>
                <div style={{ color: '#6B7280', fontSize: '0.8125rem', marginTop: '2px' }}>
                  Received {formatDate(selectedInquiry.created_at)}
                </div>
              </div>
              <button
                type="button"
                onClick={() => setSelectedInquiry(null)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', color: '#6B7280', padding: '4px' }}
              >
                <X size={20} />
              </button>
            </div>

            {/* Modal Body */}
            <div style={{ padding: '1.5rem' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '80px 1fr', gap: '0.5rem', marginBottom: '1.25rem', fontSize: '0.875rem' }}>
                <span style={{ color: '#6B7280', fontWeight: 500 }}>From:</span>
                <span style={{ color: '#111827', fontWeight: 600 }}>
                  {selectedInquiry.name} &lt;{selectedInquiry.email}&gt;
                </span>

                <span style={{ color: '#6B7280', fontWeight: 500 }}>Status:</span>
                <div>
                  <span style={{ display: 'inline-block', padding: '2px 8px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600, background: selectedInquiry.is_read ? '#E5E7EB' : '#DBEAFE', color: selectedInquiry.is_read ? '#374151' : '#1E40AF' }}>
                    {selectedInquiry.is_read ? 'Read' : 'Unread'}
                  </span>
                </div>
              </div>

              {/* Message Body */}
              <div style={{ background: '#F9FAFB', border: '1px solid #E5E7EB', borderRadius: '6px', padding: '1.25rem', color: '#1F2937', fontSize: '0.925rem', lineHeight: 1.6, whiteSpace: 'pre-wrap', wordBreak: 'break-word', marginBottom: '1.5rem' }}>
                {selectedInquiry.message}
              </div>

              {/* Action Buttons */}
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', justifyContent: 'space-between', alignItems: 'center' }}>
                <a
                  href={`mailto:${selectedInquiry.email}?subject=Re: ${encodeURIComponent(selectedInquiry.subject)}`}
                  style={{
                    display: 'inline-flex',
                    alignItems: 'center',
                    gap: '6px',
                    background: '#2563EB',
                    color: '#FFFFFF',
                    padding: '0.5rem 1rem',
                    borderRadius: '6px',
                    fontSize: '0.875rem',
                    fontWeight: 600,
                    textDecoration: 'none',
                  }}
                >
                  <Mail size={16} /> Reply via Email
                </a>

                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <button
                    type="button"
                    onClick={() => handleToggleRead(selectedInquiry)}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      background: '#F3F4F6',
                      color: '#374151',
                      border: '1px solid #D1D5DB',
                      padding: '0.5rem 0.85rem',
                      borderRadius: '6px',
                      fontSize: '0.875rem',
                      fontWeight: 500,
                      cursor: 'pointer',
                    }}
                  >
                    <CheckCircle size={14} />
                    {selectedInquiry.is_read ? 'Mark as Unread' : 'Mark as Read'}
                  </button>

                  <button
                    type="button"
                    onClick={() => handleDelete(selectedInquiry.id)}
                    disabled={isDeleting}
                    style={{
                      display: 'inline-flex',
                      alignItems: 'center',
                      gap: '6px',
                      background: '#FEF2F2',
                      color: '#DC2626',
                      border: '1px solid #FECACA',
                      padding: '0.5rem 0.85rem',
                      borderRadius: '6px',
                      fontSize: '0.875rem',
                      fontWeight: 500,
                      cursor: 'pointer',
                    }}
                  >
                    <Trash2 size={14} /> Delete
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};


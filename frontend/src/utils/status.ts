export const AVAILABILITY_STATUSES = [
  'Available',
  'Unavailable',
  'Open to Work',
  'Open to Opportunities',
  'Freelancing',
  'Currently Working',
] as const;

export type AvailabilityStatus = (typeof AVAILABILITY_STATUSES)[number];

export interface StatusMeta {
  label: AvailabilityStatus;
  slug: string;
  cssClass: string;
  color: string;
  hasPulse: boolean;
  description: string;
}

export const STATUS_CONFIG: Record<AvailabilityStatus, StatusMeta> = {
  Available: {
    label: 'Available',
    slug: 'available',
    cssClass: 'status-available',
    color: '#10B981',
    hasPulse: true,
    description: 'Green dot with subtle pulse animation',
  },
  Unavailable: {
    label: 'Unavailable',
    slug: 'unavailable',
    cssClass: 'status-unavailable',
    color: '#EF4444',
    hasPulse: false,
    description: 'Red dot',
  },
  'Open to Work': {
    label: 'Open to Work',
    slug: 'open-to-work',
    cssClass: 'status-open-to-work',
    color: '#10B981',
    hasPulse: true,
    description: 'Green dot with subtle pulse animation',
  },
  'Open to Opportunities': {
    label: 'Open to Opportunities',
    slug: 'open-to-opportunities',
    cssClass: 'status-open-to-opportunities',
    color: '#F59E0B',
    hasPulse: false,
    description: 'Amber dot',
  },
  Freelancing: {
    label: 'Freelancing',
    slug: 'freelancing',
    cssClass: 'status-freelancing',
    color: '#3B82F6',
    hasPulse: false,
    description: 'Blue dot',
  },
  'Currently Working': {
    label: 'Currently Working',
    slug: 'currently-working',
    cssClass: 'status-currently-working',
    color: '#8B5CF6',
    hasPulse: false,
    description: 'Purple dot',
  },
};

export function getStatusMeta(status?: string | null): StatusMeta {
  if (status && status in STATUS_CONFIG) {
    return STATUS_CONFIG[status as AvailabilityStatus];
  }
  return STATUS_CONFIG.Available;
}

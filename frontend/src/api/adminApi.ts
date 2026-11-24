import { apiClient, setCachedCsrfToken } from './client';
import {
  LoginRequest,
  LoginResponse,
  AuthMeResponse,
  CsrfResponse,
  MessageResponse,
  ServerStatsResponse,
} from '../types/api';
import {
  OverviewStats,
  ProjectItem,
  ProfileData,
  CategoryWithSkills,
  SkillItem,
  ExperienceItem,
  EducationItem,
  CertificationItem,
  SocialLinkItem,
  SiteSettingsData,
  DeploymentJob,
  AuditLogEntry,
  InquiryItem,
  InquiryStats,
  InquiryListResponse,
} from '../types/cms';

export const adminApi = {
  // ---------------- Authentication ----------------
  async getCsrfToken(): Promise<CsrfResponse> {
    const res = await apiClient<CsrfResponse>('/api/admin/auth/csrf', {
      method: 'GET',
      skipCsrf: true,
    });
    if (res.csrf_token) {
      setCachedCsrfToken(res.csrf_token);
    }
    return res;
  },

  async login(credentials: LoginRequest): Promise<LoginResponse> {
    await this.getCsrfToken();
    const response = await apiClient<LoginResponse>('/api/admin/auth/login', {
      method: 'POST',
      body: credentials as any,
    });
    if (response.csrf_token) {
      setCachedCsrfToken(response.csrf_token);
    }
    return response;
  },

  async getAuthStatus(): Promise<AuthMeResponse> {
    return apiClient<AuthMeResponse>('/api/admin/auth/me', {
      method: 'GET',
    });
  },

  async logout(): Promise<MessageResponse> {
    const response = await apiClient<MessageResponse>('/api/admin/auth/logout', {
      method: 'POST',
    });
    setCachedCsrfToken(null);
    return response;
  },

  async getStats(): Promise<ServerStatsResponse> {
    return apiClient<ServerStatsResponse>('/api/admin/stats', {
      method: 'GET',
    });
  },

  async changePassword(currentPassword: string, newPassword: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>('/api/admin/account/change-password', {
      method: 'POST',
      body: { current_password: currentPassword, new_password: newPassword } as any,
    });
  },

  // ---------------- CMS Overview ----------------
  async getOverview(): Promise<OverviewStats> {
    return apiClient<OverviewStats>('/api/admin/cms/overview', {
      method: 'GET',
    });
  },

  // ---------------- Projects ----------------
  async getProjects(category?: string): Promise<ProjectItem[]> {
    const query = category && category !== 'All' ? `?category=${encodeURIComponent(category)}` : '';
    return apiClient<ProjectItem[]>(`/api/admin/cms/projects${query}`, {
      method: 'GET',
    });
  },

  async getProject(id: string): Promise<ProjectItem> {
    return apiClient<ProjectItem>(`/api/admin/cms/projects/${encodeURIComponent(id)}`, {
      method: 'GET',
    });
  },

  async createProject(data: Partial<ProjectItem>): Promise<ProjectItem> {
    return apiClient<ProjectItem>('/api/admin/cms/projects', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateProject(id: string, data: Partial<ProjectItem>): Promise<ProjectItem> {
    return apiClient<ProjectItem>(`/api/admin/cms/projects/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteProject(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/projects/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  async reorderProjects(orders: { id: string; display_order: number }[]): Promise<MessageResponse> {
    return apiClient<MessageResponse>('/api/admin/cms/projects/reorder', {
      method: 'POST',
      body: { orders } as any,
    });
  },

  // ---------------- Profile ----------------
  async getProfile(): Promise<ProfileData> {
    return apiClient<ProfileData>('/api/admin/cms/profile', {
      method: 'GET',
    });
  },

  async updateProfile(data: Partial<ProfileData>): Promise<ProfileData> {
    return apiClient<ProfileData>('/api/admin/cms/profile', {
      method: 'PUT',
      body: data as any,
    });
  },

  // ---------------- Skills & Categories ----------------
  async getSkills(): Promise<CategoryWithSkills[]> {
    return apiClient<CategoryWithSkills[]>('/api/admin/cms/skills', {
      method: 'GET',
    });
  },

  async createSkillCategory(data: { id: string; title: string; description?: string; display_order?: number }): Promise<CategoryWithSkills> {
    return apiClient<CategoryWithSkills>('/api/admin/cms/categories', {
      method: 'POST',
      body: data as any,
    });
  },

  async createSkill(data: { category_id: string; name: string; level?: string; display_order?: number }): Promise<SkillItem> {
    return apiClient<SkillItem>('/api/admin/cms/skills', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateSkill(id: string, data: Partial<SkillItem>): Promise<SkillItem> {
    return apiClient<SkillItem>(`/api/admin/cms/skills/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteSkill(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/skills/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  // ---------------- Experience ----------------
  async getExperiences(): Promise<ExperienceItem[]> {
    return apiClient<ExperienceItem[]>('/api/admin/cms/experiences', {
      method: 'GET',
    });
  },

  async createExperience(data: Partial<ExperienceItem>): Promise<ExperienceItem> {
    return apiClient<ExperienceItem>('/api/admin/cms/experiences', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateExperience(id: string, data: Partial<ExperienceItem>): Promise<ExperienceItem> {
    return apiClient<ExperienceItem>(`/api/admin/cms/experiences/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteExperience(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/experiences/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  async reorderExperiences(orders: { id: string; display_order: number }[]): Promise<MessageResponse> {
    return apiClient<MessageResponse>('/api/admin/cms/experiences/reorder', {
      method: 'POST',
      body: { orders } as any,
    });
  },

  // ---------------- Education ----------------
  async getEducations(): Promise<EducationItem[]> {
    return apiClient<EducationItem[]>('/api/admin/cms/educations', {
      method: 'GET',
    });
  },

  async createEducation(data: Partial<EducationItem>): Promise<EducationItem> {
    return apiClient<EducationItem>('/api/admin/cms/educations', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateEducation(id: string, data: Partial<EducationItem>): Promise<EducationItem> {
    return apiClient<EducationItem>(`/api/admin/cms/educations/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteEducation(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/educations/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  // ---------------- Certifications ----------------
  async getCertifications(): Promise<CertificationItem[]> {
    return apiClient<CertificationItem[]>('/api/admin/cms/certifications', {
      method: 'GET',
    });
  },

  async createCertification(data: Partial<CertificationItem>): Promise<CertificationItem> {
    return apiClient<CertificationItem>('/api/admin/cms/certifications', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateCertification(id: string, data: Partial<CertificationItem>): Promise<CertificationItem> {
    return apiClient<CertificationItem>(`/api/admin/cms/certifications/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteCertification(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/certifications/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  async reorderCertifications(orders: { id: string; display_order: number }[]): Promise<MessageResponse> {
    return apiClient<MessageResponse>('/api/admin/cms/certifications/reorder', {
      method: 'POST',
      body: { orders } as any,
    });
  },

  // ---------------- Social Links ----------------
  async getSocialLinks(): Promise<SocialLinkItem[]> {
    return apiClient<SocialLinkItem[]>('/api/admin/cms/social-links', {
      method: 'GET',
    });
  },

  async createSocialLink(data: Partial<SocialLinkItem>): Promise<SocialLinkItem> {
    return apiClient<SocialLinkItem>('/api/admin/cms/social-links', {
      method: 'POST',
      body: data as any,
    });
  },

  async updateSocialLink(id: string, data: Partial<SocialLinkItem>): Promise<SocialLinkItem> {
    return apiClient<SocialLinkItem>(`/api/admin/cms/social-links/${encodeURIComponent(id)}`, {
      method: 'PUT',
      body: data as any,
    });
  },

  async deleteSocialLink(id: string): Promise<MessageResponse> {
    return apiClient<MessageResponse>(`/api/admin/cms/social-links/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    });
  },

  // ---------------- Settings ----------------
  async getSettings(): Promise<SiteSettingsData> {
    return apiClient<SiteSettingsData>('/api/admin/cms/settings', {
      method: 'GET',
    });
  },

  async updateSettings(data: Partial<SiteSettingsData>): Promise<SiteSettingsData> {
    return apiClient<SiteSettingsData>('/api/admin/cms/settings', {
      method: 'PUT',
      body: data as any,
    });
  },

  // ---------------- Deployments & Audit ----------------
  async getDeployments(limit = 10): Promise<DeploymentJob[]> {
    return apiClient<DeploymentJob[]>(`/api/admin/cms/deployments?limit=${limit}`, {
      method: 'GET',
    });
  },

  async triggerDeployment(): Promise<DeploymentJob> {
    return apiClient<DeploymentJob>('/api/admin/cms/deployments/trigger', {
      method: 'POST',
    });
  },

  async getAuditLogs(limit = 50): Promise<AuditLogEntry[]> {
    return apiClient<AuditLogEntry[]>(`/api/admin/cms/audit-logs?limit=${limit}`, {
      method: 'GET',
    });
  },

  // ---------------- Media Assets ----------------
  async uploadMedia(
    file: File,
    folder: 'projects' | 'profile' | 'settings' = 'projects'
  ): Promise<{ url: string; filename: string; content_type: string; size_bytes: number; storage_provider: string }> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('folder', folder);

    return apiClient('/api/admin/cms/media/upload', {
      method: 'POST',
      body: formData,
    });
  },

  // ---------------- Inquiries Inbox ----------------
  async getInquiryStats(): Promise<InquiryStats> {
    return apiClient<InquiryStats>('/api/admin/inquiries/stats', {
      method: 'GET',
    });
  },

  async getInquiries(params?: {
    page?: number;
    per_page?: number;
    status?: string;
    search?: string;
  }): Promise<InquiryListResponse> {
    const searchParams = new URLSearchParams();
    if (params?.page) searchParams.set('page', params.page.toString());
    if (params?.per_page) searchParams.set('per_page', params.per_page.toString());
    if (params?.status) searchParams.set('status', params.status);
    if (params?.search) searchParams.set('search', params.search);
    const qs = searchParams.toString();
    return apiClient<InquiryListResponse>(`/api/admin/inquiries${qs ? `?${qs}` : ''}`, {
      method: 'GET',
    });
  },

  async getInquiry(id: string): Promise<InquiryItem> {
    return apiClient<InquiryItem>(`/api/admin/inquiries/${id}`, {
      method: 'GET',
    });
  },

  async markInquiryRead(id: string): Promise<InquiryItem> {
    return apiClient<InquiryItem>(`/api/admin/inquiries/${id}/read`, {
      method: 'PATCH',
    });
  },

  async markInquiryUnread(id: string): Promise<InquiryItem> {
    return apiClient<InquiryItem>(`/api/admin/inquiries/${id}/unread`, {
      method: 'PATCH',
    });
  },

  async deleteInquiry(id: string): Promise<{ message: string }> {
    return apiClient<{ message: string }>(`/api/admin/inquiries/${id}`, {
      method: 'DELETE',
    });
  },
};

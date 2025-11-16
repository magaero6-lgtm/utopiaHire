import { useEffect, useState } from 'react';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import Avatar from '../components/Avatar';
import { useAuth } from '../context/AuthContext';
import apiClient from '../utils/apiClient';

function ProfilePage() {
  const { user, setUser } = useAuth();
  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    phone: '',
    location: '',
    bio: '',
    linkedin: '',
    github: '',
    portfolio: '',
    profile_picture_url: '',
  });
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    let isMounted = true;
    const loadProfile = async () => {
      try {
        const response = await apiClient.get('/profile');
        if (isMounted) {
          setForm((prev) => ({ ...prev, ...response.data }));
          setUser(response.data);
        }
      } catch (error) {
        setFeedback({ type: 'error', message: 'Unable to load profile.' });
      } finally {
        if (isMounted) setLoading(false);
      }
    };
    loadProfile();
    return () => {
      isMounted = false;
    };
  }, [setUser]);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setSaving(true);
    try {
      const response = await apiClient.put('/profile', form);
      setUser(response.data);
      setFeedback({
        type: 'success',
        message: 'Profile updated successfully.',
      });
    } catch (error) {
      setFeedback({ type: 'error', message: 'Unable to update profile.' });
    } finally {
      setSaving(false);
    }
  };

  const handleAvatarUpload = async (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    // Validate file type
    const validTypes = ['image/jpeg', 'image/png', 'image/webp'];
    if (!validTypes.includes(file.type)) {
      setFeedback({
        type: 'error',
        message: 'Invalid file type. Supported: JPG, PNG, WebP',
      });
      return;
    }

    // Validate file size (max 5MB)
    if (file.size > 5 * 1024 * 1024) {
      setFeedback({
        type: 'error',
        message: 'File too large. Maximum size: 5MB',
      });
      return;
    }

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      const response = await apiClient.post('/profile/avatar', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setUser(response.data);
      setForm((prev) => ({
        ...prev,
        profile_picture_url: response.data.profile_picture_url,
      }));
      setFeedback({
        type: 'success',
        message: 'Avatar uploaded successfully.',
      });
    } catch (error) {
      setFeedback({
        type: 'error',
        message: error.response?.data?.detail || 'Failed to upload avatar.',
      });
    } finally {
      setUploading(false);
    }
  };

  if (loading) {
    return (
      <div className="rounded-2xl border border-slate-200/60 bg-white p-8 shadow-lg dark:bg-slate-800 dark:border-slate-700/50">
        <LoadingSpinner message="Loading profile" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header className="space-y-3">
        <h1 className="text-3xl font-bold bg-gradient-to-r from-slate-900 to-brand-600 bg-clip-text text-transparent dark:from-slate-100 dark:to-purple-400">
          Profile settings
        </h1>
        <p className="max-w-2xl text-base text-slate-600 dark:text-slate-300">
          Update your profile information and upload an avatar to personalize
          your account.
        </p>
      </header>

      {/* Avatar Section */}
      <div className="rounded-2xl border border-slate-200/60 bg-white p-8 shadow-lg dark:bg-slate-800 dark:border-slate-700/50">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <Avatar user={user} size="lg" />
            <div>
              <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100 mb-1">
                Profile Avatar
              </h3>
              <p className="text-sm text-slate-600 dark:text-slate-400">
                JPG, PNG, or WebP • Max 5MB
              </p>
            </div>
          </div>
          <label className="cursor-pointer rounded-lg bg-gradient-to-r from-brand-600 to-purple-600 px-6 py-2 text-white font-semibold hover:from-brand-700 hover:to-purple-700 transition-all duration-300 disabled:opacity-50">
            {uploading ? 'Uploading...' : 'Change'}
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              onChange={handleAvatarUpload}
              disabled={uploading}
              className="hidden"
            />
          </label>
        </div>
      </div>

      <form
        onSubmit={handleSubmit}
        className="grid gap-6 rounded-2xl border border-slate-200/60 bg-white p-8 shadow-lg dark:bg-slate-800 dark:border-slate-700/50"
      >
        <div className="grid gap-6 md:grid-cols-2">
          <div>
            <label
              className="text-sm font-medium text-slate-700 dark:text-slate-200"
              htmlFor="first_name"
            >
              First name
            </label>
            <input
              id="first_name"
              name="first_name"
              value={form.first_name ?? ''}
              onChange={handleChange}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
            />
          </div>
          <div>
            <label
              className="text-sm font-medium text-slate-700 dark:text-slate-200"
              htmlFor="last_name"
            >
              Last name
            </label>
            <input
              id="last_name"
              name="last_name"
              value={form.last_name ?? ''}
              onChange={handleChange}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
            />
          </div>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label
              className="text-sm font-medium text-slate-700 dark:text-slate-200"
              htmlFor="phone"
            >
              Phone
            </label>
            <input
              id="phone"
              name="phone"
              value={form.phone ?? ''}
              onChange={handleChange}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
            />
          </div>
          <div>
            <label
              className="text-sm font-medium text-slate-700 dark:text-slate-200"
              htmlFor="location"
            >
              Location
            </label>
            <input
              id="location"
              name="location"
              value={form.location ?? ''}
              onChange={handleChange}
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
            />
          </div>
        </div>
        <div>
          <label
            className="text-sm font-medium text-slate-700 dark:text-slate-200"
            htmlFor="bio"
          >
            Bio
          </label>
          <textarea
            id="bio"
            name="bio"
            rows={4}
            value={form.bio ?? ''}
            onChange={handleChange}
            className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
          />
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {['linkedin', 'github', 'portfolio'].map((field) => (
            <div key={field}>
              <label
                className="text-sm font-medium text-slate-700 dark:text-slate-200"
                htmlFor={field}
              >
                {field.charAt(0).toUpperCase() + field.slice(1)}
              </label>
              <input
                id={field}
                name={field}
                value={form[field] ?? ''}
                onChange={handleChange}
                className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500 dark:bg-slate-900/60 dark:border-slate-700 dark:text-slate-100 placeholder:text-slate-400"
              />
            </div>
          ))}
        </div>
        <div className="mt-6 flex justify-end">
          <button
            type="submit"
            className="rounded-lg bg-gradient-to-r from-brand-600 to-brand-700 px-6 py-3 text-sm font-semibold text-white shadow-lg hover:shadow-xl hover:scale-105 transition-all duration-300 dark:from-blue-500 dark:to-purple-500"
            disabled={saving}
          >
            {saving ? <LoadingSpinner message="Saving" /> : 'Save changes'}
          </button>
        </div>
      </form>
      {feedback && (
        <Notification
          type={feedback.type}
          message={feedback.message}
          onDismiss={() => setFeedback(null)}
        />
      )}
    </div>
  );
}

export default ProfilePage;

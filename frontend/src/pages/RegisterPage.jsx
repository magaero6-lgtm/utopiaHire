import { useState } from 'react';
import { Link } from 'react-router-dom';
import LoadingSpinner from '../components/LoadingSpinner';
import Notification from '../components/Notification';
import { useAuth } from '../context/AuthContext';

const regions = [
  'Africa',
  'MENA',
  'Europe',
  'Asia',
  'North America',
  'South America',
  'Oceania',
];

const genders = ['Male', 'Female', 'Non-binary', 'Prefer not to say', 'Other'];

function RegisterPage() {
  const { register, loading } = useAuth();
  const [form, setForm] = useState({
    email: '',
    password: '',
    region: regions[0],
    gender: '',
  });
  const [error, setError] = useState(null);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError(null);
    try {
      await register(form);
    } catch (err) {
      const detail =
        err.response?.data?.detail ??
        err.message ??
        'Unable to register. Try again.';
      setError(detail);
    }
  };

  return (
    <div className="flex min-h-screen flex-col justify-center bg-white dark:bg-slate-950 px-6 py-12 transition-colors">
      {/* Logo and Back Link */}
      <div className="absolute top-6 left-6">
        <Link
          to="/"
          className="inline-flex items-center space-x-3 text-slate-900 dark:text-white"
        >
          <div className="w-8 h-8 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">UH</span>
          </div>
          <span className="text-lg font-semibold">UtopiaHire</span>
        </Link>
      </div>

      <div className="mx-auto w-full max-w-xl">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-2">
            Create Your Account
          </h1>
          <p className="text-slate-600 dark:text-slate-400">
            Join thousands of professionals advancing their careers with
            UtopiaHire
          </p>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 shadow-sm">
          {error && (
            <div className="mb-6">
              <Notification
                type="error"
                message={error}
                onDismiss={() => setError(null)}
              />
            </div>
          )}
          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div className="md:col-span-2">
                <label
                  className="block text-sm font-medium text-slate-900 dark:text-slate-200 mb-2"
                  htmlFor="email"
                >
                  Email Address
                </label>
                <input
                  id="email"
                  name="email"
                  type="email"
                  required
                  value={form.email}
                  onChange={handleChange}
                  placeholder="you@example.com"
                  className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:border-blue-500 dark:focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 transition-all"
                />
              </div>

              <div className="md:col-span-2">
                <label
                  className="block text-sm font-medium text-slate-900 dark:text-slate-200 mb-2"
                  htmlFor="password"
                >
                  Password
                </label>
                <input
                  id="password"
                  name="password"
                  type="password"
                  minLength={8}
                  required
                  value={form.password}
                  onChange={handleChange}
                  placeholder="At least 8 characters"
                  className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white placeholder:text-slate-400 dark:placeholder:text-slate-500 focus:border-blue-500 dark:focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 transition-all"
                />
                <p className="mt-2 text-xs text-slate-500 dark:text-slate-400">
                  Use 8+ characters with a mix of letters, numbers & symbols
                </p>
              </div>

              <div>
                <label
                  className="block text-sm font-medium text-slate-900 dark:text-slate-200 mb-2"
                  htmlFor="region"
                >
                  Region
                </label>
                <select
                  id="region"
                  name="region"
                  value={form.region}
                  onChange={handleChange}
                  className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white focus:border-blue-500 dark:focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 transition-all"
                >
                  {regions.map((region) => (
                    <option key={region}>{region}</option>
                  ))}
                </select>
              </div>

              <div>
                <label
                  className="block text-sm font-medium text-slate-900 dark:text-slate-200 mb-2"
                  htmlFor="gender"
                >
                  Gender (Optional)
                </label>
                <select
                  id="gender"
                  name="gender"
                  value={form.gender}
                  onChange={handleChange}
                  className="w-full rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 px-4 py-3 text-slate-900 dark:text-white focus:border-blue-500 dark:focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20 transition-all"
                >
                  <option value="">Prefer not to disclose</option>
                  {genders.map((gender) => (
                    <option key={gender}>{gender}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="pt-2">
              <button
                type="submit"
                className="w-full flex items-center justify-center rounded-lg bg-gradient-to-r from-blue-600 to-purple-600 px-4 py-3 text-sm font-semibold text-white shadow-lg hover:shadow-xl hover:from-blue-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
                disabled={loading}
              >
                {loading ? (
                  <LoadingSpinner message="Creating account" />
                ) : (
                  'Create Account'
                )}
              </button>
            </div>

            <div className="pt-2">
              <p className="text-xs text-center text-slate-500 dark:text-slate-400">
                By creating an account, you agree to our{' '}
                <Link
                  to="/terms"
                  className="text-blue-600 hover:text-blue-700 dark:text-blue-500 dark:hover:text-blue-400"
                >
                  Terms of Service
                </Link>{' '}
                and{' '}
                <Link
                  to="/privacy"
                  className="text-blue-600 hover:text-blue-700 dark:text-blue-500 dark:hover:text-blue-400"
                >
                  Privacy Policy
                </Link>
              </p>
            </div>
          </form>

          <div className="mt-6">
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-slate-200 dark:border-slate-800"></div>
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-4 bg-white dark:bg-slate-900 text-slate-500 dark:text-slate-400">
                  Already have an account?
                </span>
              </div>
            </div>

            <div className="mt-6">
              <Link
                to="/login"
                className="w-full flex items-center justify-center rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-4 py-3 text-sm font-medium text-slate-900 dark:text-white hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
              >
                Sign In Instead
              </Link>
            </div>
          </div>
        </div>

        {/* Trust Badge */}
        <div className="mt-8 text-center">
          <p className="text-xs text-slate-500 dark:text-slate-400">
            🔒 Your data is secure and encrypted • Join 10,000+ professionals
          </p>
        </div>
      </div>
    </div>
  );
}

export default RegisterPage;

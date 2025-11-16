import { Link } from 'react-router-dom';
import { useState } from 'react';

const faqs = [
  {
    category: 'Getting Started',
    questions: [
      {
        q: 'How do I create an account?',
        a: 'Click the "Get Started" button on the homepage and fill in your details. You can sign up using your email address or social media accounts.',
      },
      {
        q: 'Is UtopiaHire free to use?',
        a: 'Yes, UtopiaHire offers a free tier with access to core features. Premium features are available through our paid plans.',
      },
      {
        q: 'What regions do you support?',
        a: 'We support job seekers globally, with specialized matching for Africa, MENA, and remote positions worldwide.',
      },
    ],
  },
  {
    category: 'Resume Tools',
    questions: [
      {
        q: 'How does the resume reviewer work?',
        a: 'Upload your resume and our AI analyzes it for ATS compatibility, skill gaps, and provides actionable improvement suggestions.',
      },
      {
        q: 'What file formats are supported?',
        a: 'We support PDF, DOCX, and TXT file formats for resume uploads.',
      },
      {
        q: 'Can I download my enhanced resume?',
        a: 'Yes, after analysis you can download a professionally formatted PDF version of your enhanced resume.',
      },
    ],
  },
  {
    category: 'Interview Preparation',
    questions: [
      {
        q: 'How does the AI interviewer work?',
        a: 'Our AI conducts realistic mock interviews with scenario-based questions, provides instant feedback, and tracks your progress.',
      },
      {
        q: 'Can I practice specific interview types?',
        a: 'Yes, you can choose from technical, behavioral, and case study interviews tailored to your industry.',
      },
    ],
  },
  {
    category: 'Job Matching',
    questions: [
      {
        q: 'How are jobs matched to my profile?',
        a: 'Our algorithm analyzes your skills, experience, and preferences to match you with relevant opportunities.',
      },
      {
        q: 'Can I save jobs for later?',
        a: 'Yes, you can save interesting positions to review and apply to later from your saved jobs page.',
      },
    ],
  },
  {
    category: 'Privacy & Security',
    questions: [
      {
        q: 'How is my data protected?',
        a: 'We use industry-standard encryption and never share your personal information without consent. View our Privacy Policy for details.',
      },
      {
        q: 'Can I delete my account?',
        a: 'Yes, you can request account deletion from your settings page. All your data will be permanently removed.',
      },
      {
        q: 'Can I export my data?',
        a: 'Yes, you can download all your data at any time from the Account Settings page.',
      },
    ],
  },
];

function HelpPage() {
  const [openIndex, setOpenIndex] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  const filteredFaqs = faqs
    .map((category) => ({
      ...category,
      questions: category.questions.filter(
        (q) =>
          q.q.toLowerCase().includes(searchQuery.toLowerCase()) ||
          q.a.toLowerCase().includes(searchQuery.toLowerCase())
      ),
    }))
    .filter((category) => category.questions.length > 0);

  return (
    <div className="page-shell">
      {/* Header */}
      <div className="text-center mb-12">
        <h1 className="text-4xl font-bold text-slate-900 dark:text-white mb-4">
          How Can We Help?
        </h1>
        <p className="text-lg text-slate-600 dark:text-slate-300 max-w-2xl mx-auto">
          Find answers to common questions or contact our support team
        </p>
      </div>

      {/* Search */}
      <div className="max-w-2xl mx-auto mb-12">
        <div className="relative">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search for help..."
            className="w-full px-6 py-4 pl-12 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-shadow"
          />
          <svg
            className="absolute left-4 top-1/2 transform -translate-y-1/2 w-5 h-5 text-slate-400"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
            />
          </svg>
        </div>
      </div>

      {/* Quick Links */}
      <div className="grid md:grid-cols-3 gap-6 mb-12">
        <Link
          to="/support"
          className="p-6 bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 hover:shadow-lg transition-all group"
        >
          <div className="w-12 h-12 bg-blue-50 dark:bg-blue-950/30 rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <svg
              className="w-6 h-6 text-blue-600 dark:text-blue-400"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
            Contact Support
          </h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Get help from our support team
          </p>
        </Link>

        <Link
          to="/settings"
          className="p-6 bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 hover:shadow-lg transition-all group"
        >
          <div className="w-12 h-12 bg-purple-50 dark:bg-purple-950/30 rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <svg
              className="w-6 h-6 text-purple-600 dark:text-purple-400"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"
              />
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
            Account Settings
          </h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            Manage your account preferences
          </p>
        </Link>

        <a
          href="mailto:support@utopiahire.com"
          className="p-6 bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 hover:shadow-lg transition-all group"
        >
          <div className="w-12 h-12 bg-green-50 dark:bg-green-950/30 rounded-lg flex items-center justify-center mb-4 group-hover:scale-110 transition-transform">
            <svg
              className="w-6 h-6 text-green-600 dark:text-green-400"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
            Email Us
          </h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            support@utopiahire.com
          </p>
        </a>
      </div>

      {/* FAQ Sections */}
      <div className="max-w-4xl mx-auto">
        {filteredFaqs.map((category, catIndex) => (
          <div key={category.category} className="mb-10">
            <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-6">
              {category.category}
            </h2>
            <div className="space-y-4">
              {category.questions.map((item, qIndex) => {
                const globalIndex = `${catIndex}-${qIndex}`;
                const isOpen = openIndex === globalIndex;

                return (
                  <div
                    key={qIndex}
                    className="bg-white dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 overflow-hidden"
                  >
                    <button
                      onClick={() => setOpenIndex(isOpen ? null : globalIndex)}
                      className="w-full px-6 py-4 flex items-center justify-between text-left hover:bg-slate-50 dark:hover:bg-slate-700/50 transition-colors"
                    >
                      <span className="font-semibold text-slate-900 dark:text-white pr-4">
                        {item.q}
                      </span>
                      <svg
                        className={`w-5 h-5 text-slate-400 transition-transform flex-shrink-0 ${
                          isOpen ? 'transform rotate-180' : ''
                        }`}
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                      >
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth={2}
                          d="M19 9l-7 7-7-7"
                        />
                      </svg>
                    </button>
                    {isOpen && (
                      <div className="px-6 pb-4 text-slate-600 dark:text-slate-300 border-t border-slate-100 dark:border-slate-700 pt-4">
                        {item.a}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        ))}

        {searchQuery && filteredFaqs.length === 0 && (
          <div className="text-center py-12">
            <p className="text-slate-600 dark:text-slate-400">
              No results found for "{searchQuery}". Try a different search term
              or{' '}
              <Link
                to="/support"
                className="text-blue-600 dark:text-blue-400 hover:underline"
              >
                contact support
              </Link>
              .
            </p>
          </div>
        )}
      </div>

      {/* Still Need Help */}
      <div className="mt-16 p-8 bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950/20 dark:to-purple-950/20 rounded-2xl text-center border border-blue-100 dark:border-blue-900">
        <h3 className="text-2xl font-bold text-slate-900 dark:text-white mb-4">
          Still Need Help?
        </h3>
        <p className="text-slate-600 dark:text-slate-300 mb-6">
          Our support team is here to assist you with any questions
        </p>
        <Link
          to="/support"
          className="inline-flex items-center px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-semibold"
        >
          Contact Support
          <svg
            className="ml-2 w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M13 7l5 5m0 0l-5 5m5-5H6"
            />
          </svg>
        </Link>
      </div>
    </div>
  );
}

export default HelpPage;

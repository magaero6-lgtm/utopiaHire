function PrivacyPage() {
  return (
    <div className="page-shell">
      <section className="page-header">
        <div className="max-w-3xl space-y-4">
          <span className="chip">Trust & transparency</span>
          <h1 className="text-4xl font-black text-slate-900 dark:text-white">
            Privacy Policy
          </h1>
          <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300">
            We are committed to safeguarding your data. This policy explains how
            UtopiaHire collects, uses, stores, and protects the personal
            information you share with us while using the platform.
          </p>
        </div>
      </section>

      <div className="space-y-8">
        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            What we collect
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            We collect only the information required to provide and improve our
            services: account details, uploaded resumes, interview transcripts,
            and usage metrics. Sensitive data such as payment information is
            processed by trusted third parties and never stored on our servers.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            How we use your data
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Your information powers personalized insights, interview coaching,
            and job recommendations. We never sell personal data, and any
            aggregation happens only after anonymization.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Data security & retention
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            All uploads are encrypted in transit and at rest. We retain data for
            as long as your account remains active or as required by law. You
            can request deletion at any time, and we respond within 30 days.
          </p>
        </section>

        <section className="glass-card p-8 space-y-4">
          <h2 className="text-xl font-semibold text-slate-900 dark:text-white">
            Your choices
          </h2>
          <p className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">
            Control the data you share by updating profile settings or deleting
            your account. Contact support if you need a copy of your data or
            have questions about our practices.
          </p>
        </section>
      </div>
    </div>
  );
}

export default PrivacyPage;
